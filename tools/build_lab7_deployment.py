"""Совместимая точка входа для диаграммы развертывания по образцу."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('build_costs_deployment_reference.py')),run_name='__main__')
