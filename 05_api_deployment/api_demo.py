
from fastapi import FastAPI

# 1. Initialize the FastAPI application
app = FastAPI(
    title="Financial AI API",
    description="API for financial risk and AI services",
    version="1.0.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False
    }
)

# 2. Define the root endpoint
@app.get("/")
def root():

    return {
        "message": "Welcome to Financial AI API"
    }


# 3. Define the health check endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "financial-ai-api"
    }


# 4. Define a simple calculation endpoint
@app.get("/add")
def add(a: float, b: float):

    return {
        "a": a,
        "b": b,
        "result": a + b
    }


# 5. Define an investment return endpoint
@app.get("/return")
def calculate_return(
    initial_value: float,
    final_value: float
):

    if initial_value <= 0:

        return {
            "error": "Initial value must be positive."
        }

    profit = final_value - initial_value

    return {
        "initial_value": initial_value,
        "final_value": final_value,
        "profit": profit,
        "return_percentage": (
            profit / initial_value * 100
        )
    }
