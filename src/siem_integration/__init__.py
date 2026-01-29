"""SIEM Integration Module"""
from .wazuh import WazuhIntegration, LocalSIEMSimulator

__all__ = ['WazuhIntegration', 'LocalSIEMSimulator']
