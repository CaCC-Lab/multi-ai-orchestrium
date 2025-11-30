from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from src.api.auth import get_current_user, UserResponse, UserRole, require_role
import secrets


# Define the routers for different resource types
prototypes_router = APIRouter(prefix="/prototypes", tags=["Prototypes"])
experiments_router = APIRouter(prefix="/experiments", tags=["Experiments"])
results_router = APIRouter(prefix="/results", tags=["Results"])

# Data Models based on SIMPLE_API_DESIGN.md
class Prototype(BaseModel):
    id: str
    name: str
    description: str
    status: str = Field(default="pending", pattern="^(pending|in_progress|completed|failed)$")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    config: Optional[Dict] = Field(default={})


class Experiment(BaseModel):
    id: str
    prototype_id: str
    name: str
    parameters: Optional[Dict] = Field(default={})
    status: str = Field(default="pending", pattern="^(pending|running|completed|failed)$")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class Metrics(BaseModel):
    performance: Optional[Dict] = Field(default={})
    accuracy: Optional[Dict] = Field(default={})
    resource_usage: Optional[Dict] = Field(default={})


class Result(BaseModel):
    id: str
    experiment_id: str
    metrics: Metrics = Field(default_factory=Metrics)
    feasibility_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    notes: Optional[str] = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Request/Response Models
class CreatePrototypeRequest(BaseModel):
    name: str
    description: str
    config: Optional[Dict] = Field(default={})


class UpdatePrototypeRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(pending|in_progress|completed|failed)$")
    config: Optional[Dict] = Field(default=None)


class CreateExperimentRequest(BaseModel):
    name: str
    parameters: Optional[Dict] = Field(default={})


class UpdateExperimentStatusRequest(BaseModel):
    status: str = Field(pattern="^(running|completed|failed)$")


class UpdateExperimentRequest(BaseModel):
    name: Optional[str] = None
    parameters: Optional[Dict] = Field(default=None)
    status: Optional[str] = Field(default=None, pattern="^(pending|running|completed|failed)$")


class CreateResultRequest(BaseModel):
    metrics: Optional[Metrics] = Field(default_factory=Metrics)
    feasibility_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    notes: Optional[str] = ""


class FeasibilityReport(BaseModel):
    prototype_id: str
    overall_feasibility_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    summary: str
    experiment_count: int
    successful_experiments: int
    recommendations: List[str]


# In-memory storage for prototypes (would be database in production)
prototypes_db = {}
experiments_db = {}
results_db = {}


# Prototypes Endpoints
@prototypes_router.post("/", response_model=Prototype, status_code=201)
async def create_prototype(
    prototype_data: CreatePrototypeRequest, current_user: UserResponse = Depends(get_current_user)
):
    """Create a new prototype for feasibility testing"""
    prototype_id = f"proto_{secrets.token_hex(8)}"
    
    prototype = Prototype(
        id=prototype_id,
        name=prototype_data.name,
        description=prototype_data.description,
        config=prototype_data.config
    )
    
    prototypes_db[prototype_id] = prototype
    
    return prototype


@prototypes_router.get("/{prototype_id}", response_model=Prototype)
async def get_prototype(
    prototype_id: str, current_user: UserResponse = Depends(get_current_user)
):
    """Get a specific prototype by ID"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    return prototypes_db[prototype_id]


@prototypes_router.get("/", response_model=List[Prototype])
async def list_prototypes(
    current_user: UserResponse = Depends(get_current_user),
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip")
):
    """List all prototypes with optional filtering and pagination"""
    prototypes_list = list(prototypes_db.values())
    
    # Filter by status if provided
    if status:
        prototypes_list = [p for p in prototypes_list if p.status == status]
    
    # Apply pagination
    total = len(prototypes_list)
    prototypes_list = prototypes_list[offset:offset + limit]
    
    return prototypes_list


@prototypes_router.put("/{prototype_id}", response_model=Prototype)
async def update_prototype(
    prototype_id: str,
    prototype_data: UpdatePrototypeRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    """Update an existing prototype"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    prototype = prototypes_db[prototype_id]
    
    # Update fields that were provided
    update_data = prototype_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(prototype, field, value)
    
    prototype.updated_at = datetime.utcnow()
    
    return prototype


@prototypes_router.delete("/{prototype_id}", status_code=204)
async def delete_prototype(
    prototype_id: str, current_user: UserResponse = Depends(require_role(UserRole.ADMIN))
):
    """Delete a prototype (requires ADMIN role)"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    # Also delete associated experiments and results
    experiments_to_delete = [eid for eid, exp in experiments_db.items() if exp.prototype_id == prototype_id]
    for eid in experiments_to_delete:
        results_to_delete = [rid for rid, res in results_db.items() if res.experiment_id == eid]
        for rid in results_to_delete:
            del results_db[rid]
        del experiments_db[eid]
    
    del prototypes_db[prototype_id]
    
    return


# Experiments Endpoints
@experiments_router.post("/", response_model=Experiment, status_code=201)
async def create_experiment(
    experiment_data: CreateExperimentRequest,
    prototype_id: str,  # This would be passed in the request body or as a query parameter
    current_user: UserResponse = Depends(get_current_user)
):
    """Create a new experiment for a prototype (prototype_id in request body)"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    experiment_id = f"exp_{secrets.token_hex(8)}"
    
    experiment = Experiment(
        id=experiment_id,
        prototype_id=prototype_id,
        name=experiment_data.name,
        parameters=experiment_data.parameters
    )
    
    experiments_db[experiment_id] = experiment
    
    return experiment


@experiments_router.get("/{experiment_id}", response_model=Experiment)
async def get_experiment(
    experiment_id: str, current_user: UserResponse = Depends(get_current_user)
):
    """Get a specific experiment by ID"""
    if experiment_id not in experiments_db:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    return experiments_db[experiment_id]


@experiments_router.put("/{experiment_id}/status", response_model=Experiment)
async def update_experiment_status(
    experiment_id: str,
    status_data: UpdateExperimentStatusRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    """Update the status of an experiment"""
    if experiment_id not in experiments_db:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    experiment = experiments_db[experiment_id]
    
    # Update the status
    experiment.status = status_data.status
    
    # Update timestamps based on status
    if status_data.status == "running" and not experiment.started_at:
        experiment.started_at = datetime.utcnow()
    elif status_data.status in ["completed", "failed"] and not experiment.completed_at:
        experiment.completed_at = datetime.utcnow()
    
    return experiment


# Experiments for specific prototype - nested endpoint
@prototypes_router.post("/{prototype_id}/experiments", response_model=Experiment, status_code=201)
async def create_experiment_for_prototype(
    prototype_id: str,
    experiment_data: CreateExperimentRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    """Create a new experiment for a specific prototype"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    experiment_id = f"exp_{secrets.token_hex(8)}"
    
    experiment = Experiment(
        id=experiment_id,
        prototype_id=prototype_id,
        name=experiment_data.name,
        parameters=experiment_data.parameters
    )
    
    experiments_db[experiment_id] = experiment
    
    return experiment


@prototypes_router.get("/{prototype_id}/experiments", response_model=List[Experiment])
async def list_experiments(
    prototype_id: str, current_user: UserResponse = Depends(get_current_user)
):
    """List all experiments for a specific prototype"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    experiments_list = [exp for exp in experiments_db.values() if exp.prototype_id == prototype_id]
    
    return experiments_list


# Results Endpoints
@results_router.post("/", response_model=Result, status_code=201)
async def create_result(
    result_data: CreateResultRequest,
    experiment_id: str,  # This would be passed in the request body or as a query parameter
    current_user: UserResponse = Depends(get_current_user)
):
    """Create a new result for an experiment (experiment_id in request body)"""
    if experiment_id not in experiments_db:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    result_id = f"res_{secrets.token_hex(8)}"
    
    result = Result(
        id=result_id,
        experiment_id=experiment_id,
        metrics=result_data.metrics,
        feasibility_score=result_data.feasibility_score,
        notes=result_data.notes
    )
    
    results_db[result_id] = result
    
    return result


@results_router.get("/{result_id}", response_model=Result)
async def get_result(
    result_id: str, current_user: UserResponse = Depends(get_current_user)
):
    """Get a specific result by ID"""
    if result_id not in results_db:
        raise HTTPException(status_code=404, detail="Result not found")
    
    return results_db[result_id]


# Results for specific experiment - nested endpoint
@experiments_router.post("/{experiment_id}/results", response_model=Result, status_code=201)
async def create_result_for_experiment(
    experiment_id: str,
    result_data: CreateResultRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    """Create a new result for a specific experiment"""
    if experiment_id not in experiments_db:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    result_id = f"res_{secrets.token_hex(8)}"
    
    result = Result(
        id=result_id,
        experiment_id=experiment_id,
        metrics=result_data.metrics,
        feasibility_score=result_data.feasibility_score,
        notes=result_data.notes
    )
    
    results_db[result_id] = result
    
    return result


@experiments_router.get("/{experiment_id}/results", response_model=List[Result])
async def list_results(
    experiment_id: str, current_user: UserResponse = Depends(get_current_user)
):
    """List all results for a specific experiment"""
    if experiment_id not in experiments_db:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    results_list = [res for res in results_db.values() if res.experiment_id == experiment_id]
    
    return results_list


# Feasibility Report Endpoint
@prototypes_router.get("/{prototype_id}/feasibility-report", response_model=FeasibilityReport)
async def get_feasibility_report(
    prototype_id: str, current_user: UserResponse = Depends(get_current_user)
):
    """Get a feasibility report for a prototype"""
    if prototype_id not in prototypes_db:
        raise HTTPException(status_code=404, detail="Prototype not found")
    
    # Get all experiments for this prototype
    prototype_experiments = [exp for exp in experiments_db.values() if exp.prototype_id == prototype_id]
    experiment_count = len(prototype_experiments)
    
    # Get all results for these experiments
    experiment_ids = [exp.id for exp in prototype_experiments]
    all_results = [res for res in results_db.values() if res.experiment_id in experiment_ids]
    
    # Calculate overall feasibility score based on results
    if all_results:
        scores = [res.feasibility_score for res in all_results if res.feasibility_score is not None]
        if scores:
            overall_score = sum(scores) / len(scores)
        else:
            overall_score = None
    else:
        overall_score = None
    
    # Count successful experiments (those with completed status and a positive score)
    successful_experiments = 0
    for exp in prototype_experiments:
        if exp.status == "completed":
            exp_results = [res for res in all_results if res.experiment_id == exp.id]
            if exp_results:
                # Consider experiment successful if it has results and any positive feasibility score
                for res in exp_results:
                    if res.feasibility_score and res.feasibility_score > 0.5:
                        successful_experiments += 1
                        break
    
    report = FeasibilityReport(
        prototype_id=prototype_id,
        overall_feasibility_score=overall_score,
        summary=f"Feasibility report for prototype {prototypes_db[prototype_id].name}",
        experiment_count=experiment_count,
        successful_experiments=successful_experiments,
        recommendations=["Consider additional testing" if successful_experiments < experiment_count else "Ready for next phase"]
    )
    
    return report


# Export the routers
router = APIRouter()
router.include_router(prototypes_router)
router.include_router(experiments_router)
router.include_router(results_router)