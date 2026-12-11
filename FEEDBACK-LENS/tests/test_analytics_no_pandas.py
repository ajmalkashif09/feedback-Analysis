from pathlib import Path

def test_analytics_module_does_not_import_pandas():
    source = Path("modules/analytics.py").read_text(encoding="utf-8")
    assert "import pandas" not in source
    assert "from pandas" not in source

def test_analytics_calculations_and_charts_without_pandas():
    from modules.analytics import (
        calculate_average_rating, calculate_sentiment_counts,
        calculate_rating_distribution, calculate_category_averages,
        detect_weakest_category, calculate_date_based_trends,
        create_rating_distribution_chart, create_category_average_chart,
        create_sentiment_distribution_chart, create_feedback_volume_trend_chart,
        create_average_rating_trend_chart,
    )
    records = [
        {"id":"FB001","name":"A","category":"Delivery","rating":2,"comment":"Late","date":"2026-11-20","status":"New"},
        {"id":"FB002","name":"B","category":"Delivery","rating":4,"comment":"Fine","date":"2026-11-21","status":"Resolved"},
        {"id":"FB003","name":"C","category":"Pricing","rating":5,"comment":"Good","date":"2026-11-21","status":"New"},
    ]
    assert calculate_average_rating(records) == 3.67
    assert calculate_sentiment_counts(records) == {"Positive":2,"Neutral":0,"Negative":1}
    assert calculate_rating_distribution(records)[2] == 1
    assert calculate_category_averages(records) == {"Delivery":3.0,"Pricing":5.0}
    assert detect_weakest_category(records)["category"] == "Delivery"
    trends = calculate_date_based_trends(records)
    assert trends["dates"] == ["2026-11-20","2026-11-21"]
    for chart in (
        create_rating_distribution_chart(records),
        create_category_average_chart(records),
        create_sentiment_distribution_chart(records),
        create_feedback_volume_trend_chart(records),
        create_average_rating_trend_chart(records),
    ):
        assert chart is not None
