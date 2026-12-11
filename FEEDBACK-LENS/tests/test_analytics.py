"""
Test Suite for Analytics Module - FINAL VERSION
===============================================

Comprehensive tests for all analytics functions using the FEEDBACK-LENS schema:
- id, name, category, rating, comment, date, status

Usage (assuming modules/analytics.py exists):
    pytest test_analytics_final.py -v

Author: Member 4 (Juilee Vishal Patankar)
Updated: November 30, 2026
"""

import pytest
import json
import sys
import os
from datetime import datetime, timedelta


# Import from modules folder
sys.path.insert(0, os.path.dirname(__file__))

# This will work when analytics is in modules/ folder
# For testing purposes, we'll import directly
try:
    from modules_analytics import (
        # F2: Dashboard Calculations
        calculate_total_feedback,
        calculate_average_rating,
        calculate_low_rated_feedback,
        calculate_sentiment_counts,
        calculate_sentiment_from_rating,
        get_dashboard_metrics,
        # F6: Rating Analytics
        calculate_rating_distribution,
        calculate_category_averages,
        # F8: Category Weakness Detector
        detect_weakest_category,
        get_category_comparison,
        # F9: Feedback Trend Tracker
        calculate_date_based_trends,
        analyze_trends,
        # Helpers
        validate_feedback_data
    )
except ImportError:
    # Fallback for when imported as modules.analytics
    from modules.analytics import (
        calculate_total_feedback,
        calculate_average_rating,
        calculate_low_rated_feedback,
        calculate_sentiment_counts,
        calculate_sentiment_from_rating,
        get_dashboard_metrics,
        calculate_rating_distribution,
        calculate_category_averages,
        detect_weakest_category,
        get_category_comparison,
        calculate_date_based_trends,
        analyze_trends,
        validate_feedback_data
    )


# ============================================================================
# TEST DATA FIXTURES - 7-Field Schema
# ============================================================================

@pytest.fixture
def empty_records():
    """Empty feedback list."""
    return []


@pytest.fixture
def sample_records():
    """Sample feedback records with 7-field schema."""
    return [
        {
            "id": "FB001",
            "name": "Ajmal",
            "category": "Pricing",
            "rating": 5,
            "comment": "Great value for money",
            "date": "2026-11-20",
            "status": "Resolved"
        },
        {
            "id": "FB002",
            "name": "Ajmal",
            "category": "Food Quality",
            "rating": 1,
            "comment": "Bad taste and cold",
            "date": "2026-11-20",
            "status": "Resolved"
        },
        {
            "id": "FB003",
            "name": "Rahul",
            "category": "Customer Service",
            "rating": 3,
            "comment": "Average response time",
            "date": "2026-11-20",
            "status": "Under Review"
        },
        {
            "id": "FB004",
            "name": "Priya",
            "category": "Product Quality",
            "rating": 4,
            "comment": "Good quality product",
            "date": "2026-11-20",
            "status": "New"
        },
        {
            "id": "FB005",
            "name": "Ravi",
            "category": "Delivery",
            "rating": 2,
            "comment": "Late delivery",
            "date": "2026-11-20",
            "status": "New"
        },
        {
            "id": "FB006",
            "name": "Priya",
            "category": "Website/App",
            "rating": 5,
            "comment": "Easy to use",
            "date": "2026-11-21",
            "status": "Resolved"
        },
    ]


# ============================================================================
# DATA VALIDATION TESTS - Strengthened Validation
# ============================================================================

class TestDataValidation:
    """Tests for strengthened data validation."""

    def test_validate_valid_records(self, sample_records):
        """Test validation with valid records."""
        is_valid, message = validate_feedback_data(sample_records)
        assert is_valid == True

    def test_validate_rating_must_be_integer(self):
        """Test that rating must be an integer."""
        invalid = [{"id": "1", "name": "Test", "category": "P", "rating": 3.5, "comment": "X", "date": "2026-11-20", "status": "New"}]
        is_valid, message = validate_feedback_data(invalid)
        assert is_valid == False
        assert "integer" in message.lower()

    def test_validate_rating_in_range_1_to_5(self):
        """Test that rating must be 1-5."""
        invalid = [{"id": "1", "name": "Test", "category": "P", "rating": 6, "comment": "X", "date": "2026-11-20", "status": "New"}]
        is_valid, message = validate_feedback_data(invalid)
        assert is_valid == False
        assert "1-5" in message

    def test_validate_status_must_be_valid(self):
        """Test that status must be New, Under Review, or Resolved."""
        invalid = [{"id": "1", "name": "Test", "category": "P", "rating": 3, "comment": "X", "date": "2026-11-20", "status": "Invalid"}]
        is_valid, message = validate_feedback_data(invalid)
        assert is_valid == False
        assert "status" in message.lower()

    def test_validate_date_format_yyyy_mm_dd(self):
        """Test that date must follow YYYY-MM-DD format."""
        invalid = [{"id": "1", "name": "Test", "category": "P", "rating": 3, "comment": "X", "date": "11-20-2026", "status": "New"}]
        is_valid, message = validate_feedback_data(invalid)
        assert is_valid == False
        assert "YYYY-MM-DD" in message

    def test_validate_missing_required_field(self):
        """Test that all required fields must be present."""
        invalid = [{"id": "1", "name": "Test", "category": "P", "rating": 3, "comment": "X", "status": "New"}]  # Missing date
        is_valid, message = validate_feedback_data(invalid)
        assert is_valid == False
        assert "date" in message.lower()

    def test_validate_empty_records(self, empty_records):
        """Test with no records."""
        is_valid, message = validate_feedback_data(empty_records)
        assert is_valid == False


# ============================================================================
# SENTIMENT CALCULATION TESTS
# ============================================================================

class TestSentimentCalculation:
    """Tests for sentiment calculation from rating."""

    def test_negative_sentiment(self):
        assert calculate_sentiment_from_rating(1) == "Negative"
        assert calculate_sentiment_from_rating(2) == "Negative"

    def test_neutral_sentiment(self):
        assert calculate_sentiment_from_rating(3) == "Neutral"

    def test_positive_sentiment(self):
        assert calculate_sentiment_from_rating(4) == "Positive"
        assert calculate_sentiment_from_rating(5) == "Positive"


# ============================================================================
# F2: DASHBOARD CALCULATIONS - TESTS
# ============================================================================

class TestDashboardCalculations:
    """Tests for F2 dashboard metrics."""

    def test_calculate_total_feedback(self, sample_records):
        result = calculate_total_feedback(sample_records)
        assert result == 6
        assert isinstance(result, int)

    def test_calculate_average_rating(self, sample_records):
        result = calculate_average_rating(sample_records)
        # Ratings: 5, 1, 3, 4, 2, 5 = 20/6 = 3.33
        assert result == 3.33
        assert isinstance(result, float)

    def test_calculate_low_rated_feedback(self, sample_records):
        result = calculate_low_rated_feedback(sample_records)
        # Ratings 1-2: id FB002 (1 star), id FB005 (2 stars)
        assert result == 2


# ============================================================================
# F6: RATING ANALYTICS - TESTS
# ============================================================================

class TestRatingAnalytics:
    """Tests for F6 rating analytics functions."""

    def test_calculate_rating_distribution(self, sample_records):
        result = calculate_rating_distribution(sample_records)
        assert result[1] == 1
        assert result[2] == 1
        assert result[3] == 1
        assert result[4] == 1
        assert result[5] == 2


# ============================================================================
# F8: CATEGORY WEAKNESS DETECTOR - TESTS
# ============================================================================

class TestCategoryWeaknessDetector:
    """Tests for F8 category weakness detection."""

    def test_detect_weakest_category(self, sample_records):
        result = detect_weakest_category(sample_records)
        assert result["has_data"] == True
        # Delivery has 1 record with rating 2 = 2.0 (lowest or tied)


# ============================================================================
# F9: FEEDBACK TREND TRACKER - TESTS with Date Handling
# ============================================================================

class TestFeedbackTrendTracker:
    """Tests for F9 trend tracking with robust date handling."""

    def test_calculate_date_based_trends_valid_dates(self, sample_records):
        """Test trend calculation with valid dates."""
        result = calculate_date_based_trends(sample_records)
        assert result["has_data"] == True
        assert len(result["dates"]) == 2  # 2026-11-20 and 2026-11-21

    def test_calculate_date_trends_skip_invalid_dates(self):
        """Test that invalid dates are skipped record-by-record."""
        mixed_records = [
            {"id": "1", "name": "A", "category": "P", "rating": 5, "comment": "X", "date": "2026-11-20", "status": "New"},
            {"id": "2", "name": "B", "category": "P", "rating": 3, "comment": "X", "date": "invalid-date", "status": "New"},  # Invalid date
            {"id": "3", "name": "C", "category": "P", "rating": 4, "comment": "X", "date": "2026-11-21", "status": "New"},
        ]
        result = calculate_date_based_trends(mixed_records)
        # Should have data from records 1 and 3, skipping record 2
        assert result["has_data"] == True
        assert len(result["dates"]) == 2  # 2026-11-20 and 2026-11-21

    def test_calculate_date_trends_skip_missing_dates(self):
        """Test that records with missing date field are skipped."""
        mixed_records = [
            {"id": "1", "name": "A", "category": "P", "rating": 5, "comment": "X", "date": "2026-11-20", "status": "New"},
            {"id": "2", "name": "B", "category": "P", "rating": 3, "comment": "X", "status": "New"},  # Missing date field
            {"id": "3", "name": "C", "category": "P", "rating": 4, "comment": "X", "date": "2026-11-21", "status": "New"},
        ]
        result = calculate_date_based_trends(mixed_records)
        assert result["has_data"] == True
        assert len(result["dates"]) == 2

    def test_analyze_trends_with_valid_data(self, sample_records):
        """Test trend analysis with valid data."""
        result = analyze_trends(sample_records)
        assert result["trend_direction"] in ["improving", "declining", "stable"]


# ============================================================================
# SAMPLE DATA LOAD TEST
# ============================================================================

def test_load_sample_data():
    """Test loading sample_feedback_corrected.json with 7-field schema."""
    try:
        with open("sample_feedback_corrected.json", "r") as f:
            records = json.load(f)

        assert len(records) >= 50, "Sample data should have at least 50 records"

        # Validate all records
        is_valid, message = validate_feedback_data(records)
        assert is_valid, f"Sample data validation failed: {message}"

        print(f"✓ Sample data loaded successfully: {len(records)} records")
    except FileNotFoundError:
        pytest.skip("sample_feedback_corrected.json not found")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
