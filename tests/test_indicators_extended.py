import pytest
import pandas as pd
import numpy as np
from src.ta.indicators import TechnicalIndicators

class TestExtendedIndicators:
    """测试扩展技术指标"""
    
    @pytest.fixture
    def sample_data(self):
        """生成测试数据"""
        np.random.seed(42)
        n = 100
        dates = pd.date_range('2024-01-01', periods=n, freq='1h')
        close = 50000 + np.cumsum(np.random.randn(n) * 100)
        high = close + np.abs(np.random.randn(n) * 50)
        low = close - np.abs(np.random.randn(n) * 50)
        volume = np.random.randint(1000, 10000, n)
        
        return pd.DataFrame({
            'timestamp': dates,
            'open': close + np.random.randn(n) * 20,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume
        }).set_index('timestamp')
    
    def test_atr(self, sample_data):
        """测试 ATR (Average True Range)"""
        result = TechnicalIndicators.atr(sample_data, period=14)
        assert len(result) == len(sample_data)
        assert result.iloc[-1] > 0  # ATR 应该是正数
        assert not result.iloc[13:].isna().any()  # 14 周期后无 NaN
    
    def test_stochastic(self, sample_data):
        """测试 Stochastic Oscillator"""
        result = TechnicalIndicators.stochastic(sample_data, k_period=14, d_period=3)
        assert 'k' in result
        assert 'd' in result
        assert len(result['k']) == len(sample_data)
        # %K 和 %D 通常在 0-100 之间
        assert result['k'].iloc[-1] >= 0
        assert result['k'].iloc[-1] <= 100
    
    def test_adx(self, sample_data):
        """测试 ADX (Average Directional Index)"""
        result = TechnicalIndicators.adx(sample_data, period=14)
        assert 'adx' in result
        assert 'plus_di' in result
        assert 'minus_di' in result
        # ADX 在 0-100 之间
        assert result['adx'].iloc[-1] >= 0
        assert result['adx'].iloc[-1] <= 100
    
    def test_cci(self, sample_data):
        """测试 CCI (Commodity Channel Index)"""
        result = TechnicalIndicators.cci(sample_data, period=20)
        assert len(result) == len(sample_data)
        # CCI 通常在 -200 到 +200 之间
        assert result.iloc[-1] > -500
        assert result.iloc[-1] < 500
    
    def test_ichimoku(self, sample_data):
        """测试 Ichimoku Cloud"""
        # 需要更多数据点
        np.random.seed(42)
        n = 150
        dates = pd.date_range('2024-01-01', periods=n, freq='1h')
        close = 50000 + np.cumsum(np.random.randn(n) * 100)
        high = close + np.abs(np.random.randn(n) * 50)
        low = close - np.abs(np.random.randn(n) * 50)
        
        data = pd.DataFrame({
            'timestamp': dates,
            'high': high,
            'low': low,
            'close': close
        }).set_index('timestamp')
        
        result = TechnicalIndicators.ichimoku(data)
        assert 'tenkan_sen' in result
        assert 'kijun_sen' in result
        assert 'senkou_span_a' in result
        assert 'senkou_span_b' in result
        assert 'chikou_span' in result
    
    def test_williams_r(self, sample_data):
        """测试 Williams %R"""
        result = TechnicalIndicators.williams_r(sample_data, period=14)
        assert len(result) == len(sample_data)
        # Williams %R 在 -100 到 0 之间
        assert result.iloc[-1] >= -100
        assert result.iloc[-1] <= 0
    
    def test_mfi(self, sample_data):
        """测试 MFI (Money Flow Index)"""
        result = TechnicalIndicators.mfi(sample_data, period=14)
        assert len(result) == len(sample_data)
        # MFI 在 0-100 之间
        assert result.iloc[-1] >= 0
        assert result.iloc[-1] <= 100
