import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.agents.sql_analyst.services.visualization_builder import build_visualization


def _task(task_id, description, columns, rows):
    return {
        "task_id": task_id,
        "description": description,
        "results": {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        },
    }


class TestVisualizationBuilder(unittest.TestCase):

    def test_empty_result_returns_text(self):
        task = _task("task_1", "Bookings in 2030", ["booking_id"], [])

        viz = build_visualization(task)

        self.assertEqual(viz.type, "text")
        self.assertIn("No matching records", viz.answer)

    def test_single_scalar_returns_text(self):
        task = _task("task_1", "Total bookings", ["total_bookings"], [{"total_bookings": 1245}])

        viz = build_visualization(task)

        self.assertEqual(viz.type, "text")
        self.assertEqual(viz.answer, "Total Bookings: 1245")

    def test_single_column_multi_row_returns_list(self):
        task = _task(
            "task_1",
            "All hotel names",
            ["hotel_name"],
            [{"hotel_name": "A"}, {"hotel_name": "B"}, {"hotel_name": "C"}],
        )

        viz = build_visualization(task)

        self.assertEqual(viz.type, "list")
        self.assertEqual(viz.items, ["A", "B", "C"])

    def test_multiple_measures_returns_bar_chart(self):
        task = _task(
            "task_1",
            "Bookings and revenue per hotel",
            ["hotel_name", "booking_count", "total_revenue"],
            [
                {"hotel_name": "Grand Plaza", "booking_count": 50, "total_revenue": 12000},
                {"hotel_name": "Ocean View", "booking_count": 48, "total_revenue": 15000},
            ],
        )

        viz = build_visualization(task)

        self.assertEqual(viz.type, "chart")
        self.assertEqual(viz.chart_type, "bar")
        self.assertEqual(viz.x_key, "hotel_name")
        self.assertEqual({series.key for series in viz.series}, {"booking_count", "total_revenue"})

    def test_single_measure_small_row_count_returns_pie_chart(self):
        task = _task(
            "task_1",
            "Revenue share by hotel",
            ["hotel_name", "total_revenue"],
            [
                {"hotel_name": "Grand Plaza", "total_revenue": 12000},
                {"hotel_name": "Ocean View", "total_revenue": 15000},
            ],
        )

        viz = build_visualization(task)

        self.assertEqual(viz.type, "chart")
        self.assertEqual(viz.chart_type, "pie")

    def test_single_measure_large_row_count_returns_bar_chart(self):
        rows = [{"hotel_name": f"Hotel {i}", "total_revenue": i * 100} for i in range(10)]
        task = _task("task_1", "Revenue by hotel", ["hotel_name", "total_revenue"], rows)

        viz = build_visualization(task)

        self.assertEqual(viz.type, "chart")
        self.assertEqual(viz.chart_type, "bar")

    def test_date_dimension_returns_line_chart(self):
        task = _task(
            "task_1",
            "Monthly revenue",
            ["booking_month", "total_revenue"],
            [
                {"booking_month": "2024-01", "total_revenue": 1000},
                {"booking_month": "2024-02", "total_revenue": 1500},
                {"booking_month": "2024-03", "total_revenue": 900},
            ],
        )

        viz = build_visualization(task)

        self.assertEqual(viz.type, "chart")
        self.assertEqual(viz.chart_type, "line")
        self.assertEqual(viz.x_key, "booking_month")

    def test_identifier_column_is_treated_as_dimension_not_measure(self):
        task = _task(
            "task_1",
            "Revenue by hotel id",
            ["hotel_id", "total_revenue"],
            [{"hotel_id": 12, "total_revenue": 12000}, {"hotel_id": 45, "total_revenue": 15000}],
        )

        viz = build_visualization(task)

        self.assertEqual(viz.type, "chart")
        self.assertEqual(viz.x_key, "hotel_id")
        self.assertEqual([series.key for series in viz.series], ["total_revenue"])

    def test_no_clean_dimension_measure_split_returns_table(self):
        task = _task(
            "task_1",
            "Hotel and city details",
            ["hotel_name", "city", "star_rating_category"],
            [{"hotel_name": "A", "city": "NYC", "star_rating_category": "Luxury"}],
        )

        viz = build_visualization(task)

        self.assertEqual(viz.type, "table")
        self.assertEqual(viz.columns, ["hotel_name", "city", "star_rating_category"])


if __name__ == "__main__":
    unittest.main()
