import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.agents.sql_analyst.services.memory_retriever import (
    build_turn_index,
    build_turn_memory,
    retrieve_turns_by_indices,
)


class TestMemoryRetriever(unittest.TestCase):

    def test_build_turn_memory_stores_complete_dataset_without_task_ids(self):
        execution_plan = [
            {
                "task_id": "task_1",
                "description": "Top 5 hotels by booking count and revenue",
                "required_tables": ["hotels", "bookings", "payments"],
                "depends_on": [],
                "expected_output": "5 hotels",
            }
        ]
        completed_tasks = [
            {
                "task_id": "task_1",
                "description": "Top 5 hotels by booking count and revenue",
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
        ]

        memory = build_turn_memory(
            turn_index=1,
            question="Top 5 hotels",
            resolved_question="Top 5 hotels",
            execution_plan=execution_plan,
            completed_tasks=completed_tasks,
            max_rows=None,
        )

        self.assertEqual(memory["turn_index"], 1)
        self.assertEqual(memory["tables_used"], ["hotels", "bookings", "payments"])
        self.assertNotIn("task_id", str(memory))
        self.assertNotIn("generated_sql", str(memory))
        self.assertEqual(memory["datasets"][0]["row_count"], 2)
        self.assertEqual(len(memory["datasets"][0]["rows"]), 2)
        self.assertFalse(memory["datasets"][0]["truncated"])

    def test_build_turn_memory_respects_configurable_max_rows(self):
        completed_tasks = [
            {
                "description": "Hotels",
                "results": {
                    "columns": ["hotel_id"],
                    "rows": [{"hotel_id": 1}, {"hotel_id": 2}, {"hotel_id": 3}],
                },
            }
        ]

        memory = build_turn_memory(
            turn_index=1,
            question="Hotels",
            resolved_question="Hotels",
            execution_plan=[],
            completed_tasks=completed_tasks,
            max_rows=2,
        )

        self.assertEqual(memory["datasets"][0]["row_count"], 3)
        self.assertEqual(len(memory["datasets"][0]["rows"]), 2)
        self.assertTrue(memory["datasets"][0]["truncated"])

    def test_build_turn_index_excludes_rows_and_respects_window(self):
        history = [
            {
                "turn_index": 1,
                "question": "Q1",
                "resolved_question": "Q1",
                "tables_used": ["hotels"],
                "datasets": [{"description": "D1", "columns": ["hotel_id"], "row_count": 5, "rows": [{"hotel_id": 1}]}],
            },
            {
                "turn_index": 2,
                "question": "Q2",
                "resolved_question": "Q2",
                "tables_used": ["rooms"],
                "datasets": [{"description": "D2", "columns": ["room_id"], "row_count": 3, "rows": [{"room_id": 9}]}],
            },
        ]

        full_index = build_turn_index(history)
        self.assertEqual(len(full_index), 2)
        self.assertNotIn("rows", full_index[0]["datasets"][0])

        windowed_index = build_turn_index(history, index_window=1)
        self.assertEqual(len(windowed_index), 1)
        self.assertEqual(windowed_index[0]["turn_index"], 2)

    def test_retrieve_turns_by_indices_returns_complete_selected_turns(self):
        history = [
            {"turn_index": 1, "question": "Q1", "datasets": [{"rows": [{"id": 1}, {"id": 2}]}]},
            {"turn_index": 2, "question": "Q2", "datasets": [{"rows": [{"id": 3}]}]},
            {"turn_index": 3, "question": "Q3", "datasets": [{"rows": [{"id": 4}]}]},
        ]

        self.assertEqual(retrieve_turns_by_indices(history, [1], is_follow_up=False), [])
        self.assertEqual(
            retrieve_turns_by_indices(history, [1, 3], is_follow_up=True),
            [history[0], history[2]],
        )
        self.assertEqual(
            retrieve_turns_by_indices(history, [], is_follow_up=True),
            [history[2]],
        )


if __name__ == "__main__":
    unittest.main()
