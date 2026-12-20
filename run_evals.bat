@echo off
cd /d C:\Users\Admin\Workspaces\FinnacleDesk
set MODEL_MODE=replay
uv run pytest evals
