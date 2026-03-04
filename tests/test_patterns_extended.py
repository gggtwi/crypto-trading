import pytest
import pandas as pd
import numpy as np
from src.ta.patterns import CandlestickPatterns

class TestExtendedPatterns:
    """测试扩展 K 线形态"""
    
    @pytest.fixture
    def sample_data(self):
        """生成测试数据"""
        np.random.seed(42)
        n = 100
        dates = pd.date_range('2024-01-01', periods=n, freq='1h')
        close = 50000 + np.cumsum(np.random.randn(n) * 100)
        high = close + np.abs(np.random.randn(n) * 50)
        low = close - np.abs(np.random.randn(n) * 50)
        open_price = close + np.random.randn(n) * 30
        
        return pd.DataFrame({
            'timestamp': dates,
            'open': open_price,
            'high': high,
            'low': low,
            'close': close
        }).set_index('timestamp')
    
    def test_morning_star(self, sample_data):
        """测试 Morning Star 形态"""
        result = CandlestickPatterns.morning_star(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
        assert set(result.dropna().unique()).issubset({0, 1, -1})
    
    def test_evening_star(self, sample_data):
        """测试 Evening Star 形态"""
        result = CandlestickPatterns.evening_star(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
    
    def test_three_white_soldiers(self, sample_data):
        """测试 Three White Soldiers 形态"""
        result = CandlestickPatterns.three_white_soldiers(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
    
    def test_three_black_crows(self, sample_data):
        """测试 Three Black Crows 形态"""
        result = CandlestickPatterns.three_black_crows(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
    
    def test_harami(self, sample_data):
        """测试 Harami 形态"""
        result = CandlestickPatterns.harami(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
    
    def test_piercing_line(self, sample_data):
        """测试 Piercing Line 形态"""
        result = CandlestickPatterns.piercing_line(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
    
    def test_dark_cloud_cover(self, sample_data):
        """测试 Dark Cloud Cover 形态"""
        result = CandlestickPatterns.dark_cloud_cover(sample_data)
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
    
    def test_detect_all_patterns(self, sample_data):
        """测试 detect_all_patterns 包含新形态"""
        result = CandlestickPatterns.detect_all_patterns(sample_data)
        assert isinstance(result, pd.DataFrame)
        # 检查新形态列存在
        new_patterns = ['morning_star', 'evening_star', 'three_white_soldiers', 
                       'three_black_crows', 'harami', 'piercing_line', 'dark_cloud_cover']
        for pattern in new_patterns:
            assert pattern in result.columns
