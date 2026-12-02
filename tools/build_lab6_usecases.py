"""Совместимая точка входа для актуальной диаграммы прецедентов экономистов."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('build_costs_usecases_two_columns.py')),run_name='__main__')
