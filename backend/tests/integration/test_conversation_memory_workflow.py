import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

os.environ.setdefault("DATABASE_URL", "postgresql://user:pass@localhost:5432/test_db")
os.environ.setdefault("GROQ_API_KEY", "test-groq-key")
os.environ.setdefault("GROQ_MODEL", "llama-3.3-70b-versatile")

from app.agents.sql_analyst.schemas.context import ContextResolution
from app.agents.sql_analyst.schemas.state import append_turn_memory
from app.agents.sql_analyst.schemas.task import AnalyticsPlan, AnalyticsTask
from app.core.config import settings

with patch("sqlalchemy.inspect"):
    from app.agents.sql_analyst.workflow import build_workflow


MOCK_SCHEMA = {
    "hotels": {"columns": ["hotel_id", "hotel_name", "city"]},
    "bookings": {"columns": ["booking_id", "hotel_id", "guest_id"]},
    "payments": {"columns": ["payment_id", "booking_id", "amount"]},
}


class TestConversationMemoryWorkflow(unittest.TestCase):

    def test_append_turn_memory_caps_history_length(self):
        history = []
        max_turns = settings.MEMORY_MAX_HISTORY_TURNS
        for idx in range(1, max_turns + 5):
            history = append_turn_memory(history, [{"turn_index": idx}])

        self.assertEqual(len(history), max_turns)
        self.assertEqual(history[0]["turn_index"], 5)
        self.assertEqual(history[-1]["turn_index"], max_turns + 4)

    @patch("app.agents.sql_analyst.workflow.task_executor")
    @patch("app.agents.sql_analyst.workflow.schema_repository")
    @patch("app.agents.sql_analyst.nodes.plan_tasks.llm_provider")
    @patch("app.agents.sql_analyst.nodes.manage_context.llm_provider")
    def test_multiturn_followup_and_thread_isolation(
        self,
        mock_context_llm,
        mock_plan_llm,
        mock_schema_repo,
        mock_task_executor,
    ):
        mock_schema_repo.get_database_schema.return_value = MOCK_SCHEMA

        # Turn 1 plan & execution (manage_context is skipped when history is empty)
        turn1_plan = AnalyticsPlan(
            tasks=[
                AnalyticsTask(
                    task_id="task_1",
                    description="Top 5 hotels by booking count and total revenue",
                    required_tables=["hotels", "bookings", "payments"],
                    depends_on=[],
                    expected_output="5 hotels with counts and revenue",
                )
            ]
        )
        turn1_exec = {
            "completed_tasks": [
                {
                    "task_id": "task_1",
                    "description": "Top 5 hotels by booking count and total revenue",
                    "generated_sql": "SELECT ...",
                    "validated_sql": "SELECT ...",
                    "results": {
                        "columns": ["hotel_id", "hotel_name", "booking_count", "total_revenue"],
                        "rows": [
                            {"hotel_id": 12, "hotel_name": "Grand Plaza", "booking_count": 50, "total_revenue": 12000},
                            {"hotel_id": 45, "hotel_name": "Ocean View", "booking_count": 48, "total_revenue": 15000},
                        ],
                    },
                    "status": "completed",
                }
            ],
            "task_results": {"task_1": {"status": "completed"}},
        }

        # Turn 2 context & plan & execution
        turn2_context = ContextResolution(
            resolved_question="Among the top 5 hotels from turn 1, which one has the highest total revenue?",
            is_follow_up=True,
            relevant_turn_indices=[1],
            relevant_context="Comparing the top hotels from Turn 1 by total revenue.",
        )
        turn2_plan = AnalyticsPlan(
            tasks=[
                AnalyticsTask(
                    task_id="task_1",
                    description="Find the hotel with highest revenue among hotel_id IN (12, 45)",
                    required_tables=["hotels", "bookings", "payments"],
                    depends_on=[],
                    expected_output="Single hotel with highest revenue",
                )
            ]
        )
        turn2_exec = {
            "completed_tasks": [
                {
                    "task_id": "task_1",
                    "description": "Find the hotel with highest revenue among hotel_id IN (12, 45)",
                    "generated_sql": "SELECT ... LIMIT 1",
                    "validated_sql": "SELECT ... LIMIT 1",
                    "results": {
                        "columns": ["hotel_id", "hotel_name", "total_revenue"],
                        "rows": [
                            {"hotel_id": 45, "hotel_name": "Ocean View", "total_revenue": 15000},
                        ],
                    },
                    "status": "completed",
                }
            ],
            "task_results": {"task_1": {"status": "completed"}},
        }

        # Thread B independent turn
        thread_b_plan = AnalyticsPlan(
            tasks=[
                AnalyticsTask(
                    task_id="task_1",
                    description="Independent query on thread B",
                    required_tables=["hotels"],
                    depends_on=[],
                    expected_output="Hotels",
                )
            ]
        )
        thread_b_exec = {
            "completed_tasks": [
                {
                    "task_id": "task_1",
                    "description": "Independent query on thread B",
                    "generated_sql": "SELECT * FROM hotels",
                    "validated_sql": "SELECT * FROM hotels",
                    "results": {"columns": ["hotel_id"], "rows": [{"hotel_id": 99}]},
                    "status": "completed",
                }
            ],
            "task_results": {"task_1": {"status": "completed"}},
        }

        mock_context_llm.generate_structured.side_effect = [turn2_context]
        mock_plan_llm.generate_structured.side_effect = [turn1_plan, turn2_plan, thread_b_plan]
        mock_task_executor.execute.side_effect = [turn1_exec, turn2_exec, thread_b_exec]

        graph = build_workflow()
        config_a = {"configurable": {"thread_id": "thread-a"}}
        config_b = {"configurable": {"thread_id": "thread-b"}}

        # Turn 1 on thread A
        res1 = graph.invoke({"question": "Find top 5 hotels by booking count and revenue"}, config=config_a)
        self.assertEqual(len(res1["conversation_history"]), 1)
        self.assertEqual(res1["conversation_history"][0]["turn_index"], 1)
        self.assertEqual(len(res1["conversation_history"][0]["datasets"][0]["rows"]), 2)

        # Turn 2 on thread A (follow-up)
        res2 = graph.invoke({"question": "Now get me which one has the highest revenue among these 5."}, config=config_a)
        self.assertTrue(res2["is_follow_up"])
        self.assertEqual(res2["relevant_turn_indices"], [1])
        self.assertEqual(len(res2["retrieved_memory"]), 1)
        self.assertEqual(res2["retrieved_memory"][0]["turn_index"], 1)
        self.assertEqual(len(res2["conversation_history"]), 2)

        # Verify Context Manager received metadata-only Turn Index (no rows)
        context_prompt_turn2 = mock_context_llm.generate_structured.call_args_list[0].kwargs["prompt"]
        self.assertIn("CONVERSATION TURN INDEX", context_prompt_turn2)
        self.assertNotIn("Ocean View", context_prompt_turn2)

        # Verify Planner received complete PREVIOUS TURN RESULTS without prior task_id
        planner_prompt_turn2 = mock_plan_llm.generate_structured.call_args_list[1].kwargs["prompt"]
        self.assertIn("PREVIOUS TURN RESULTS", planner_prompt_turn2)
        self.assertIn("Ocean View", planner_prompt_turn2)
        self.assertNotIn(
            "task_id",
            planner_prompt_turn2.split("PREVIOUS TURN RESULTS (HISTORICAL REFERENCE DATA ONLY):")[1],
        )

        # Turn 1 on thread B must be completely isolated from thread A
        res_b = graph.invoke({"question": "Which one has the highest revenue?"}, config=config_b)
        self.assertFalse(res_b["is_follow_up"])
        self.assertEqual(len(res_b["conversation_history"]), 1)
        self.assertEqual(res_b["conversation_history"][0]["datasets"][0]["rows"], [{"hotel_id": 99}])

        # Verify checkpoint state inspection for thread A
        state_a = graph.get_state(config_a)
        self.assertEqual(len(state_a.values["conversation_history"]), 2)
        state_b = graph.get_state(config_b)
        self.assertEqual(len(state_b.values["conversation_history"]), 1)


if __name__ == "__main__":
    unittest.main()
