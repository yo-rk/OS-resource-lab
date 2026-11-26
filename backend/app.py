"""Local API and built React application, served on the same origin."""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from oslab.lab import simulate, validate_data, ALGORITHMS

app = FastAPI(title='OS Resource Lab', version='1.0.0')

class SimulationRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    module: str = Field(max_length=20)
    algorithm: str = Field(max_length=40)
    data: dict

@app.get('/api/health')
def health():
    return {'status':'ok', 'mode':'simulation'}

@app.post('/api/validate')
def validate_input(request: SimulationRequest):
    try:
        validate_data(request.module, request.data)
        if request.algorithm not in ALGORITHMS[request.module]: raise ValueError('Unknown algorithm.')
        return {'valid':True}
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc

@app.post('/api/simulate')
def run(request: SimulationRequest):
    try:
        result = simulate(request.module, request.data, request.algorithm)
        result['comparison'] = [{'algorithm':a, **simulate(request.module, request.data, a)['metrics']} for a in ALGORITHMS[request.module]]
        return result
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc

DIST = Path(__file__).resolve().parents[1] / 'dist'
if DIST.exists():
    app.mount('/', StaticFiles(directory=DIST, html=True), name='frontend')
