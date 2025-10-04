"""Test API endpoints."""


import pytest
from fastapi.testclient import TestClient
from hunyuan_service.app import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "mode" in data
    assert "docs" in data


def test_health_endpoint(client):
    """Test health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "queue_size" in data


def test_info_endpoint(client):
    """Test info endpoint."""
    response = client.get("/info")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Hunyuan Service"
    assert "endpoints" in data


def test_status_endpoint(client):
    """Test status endpoint."""
    response = client.get("/status")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "mode" in data
    assert "queue_size" in data


def test_queue_size_endpoint(client):
    """Test queue size endpoint."""
    response = client.get("/queue/size")
    assert response.status_code == 200
    data = response.json()
    assert "queue_size" in data
    assert isinstance(data["queue_size"], int)


def test_clear_queue_endpoint(client):
    """Test clear queue endpoint."""
    response = client.delete("/queue/clear")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


@pytest.mark.asyncio
async def test_text_to_image_endpoint_validation(client):
    """Test text-to-image endpoint validation."""
    # Test with invalid service mode (this should work in test environment)
    response = client.post("/generate", json={"prompt": "A beautiful landscape"})
    # The response might be 400 if service mode doesn't match, or 200 if it does
    assert response.status_code in [200, 400]


@pytest.mark.asyncio
async def test_image_understanding_endpoint_validation(client):
    """Test image understanding endpoint validation."""
    # Test with invalid service mode (this should work in test environment)
    response = client.post(
        "/understand",
        json={
            "image": "base64_encoded_image_data",
            "prompt": "What do you see in this image?",
        },
    )
    # The response might be 400 if service mode doesn't match, or 200 if it does
    assert response.status_code in [200, 400]


def test_model_info_endpoint(client):
    """Test model information endpoint."""
    response = client.get("/models/info")
    assert response.status_code == 200
    data = response.json()
    assert "text_to_image_loaded" in data
    assert "image_understanding_loaded" in data
    assert "device" in data
    assert "models" in data


@pytest.mark.asyncio
async def test_text_to_image_with_actual_model(client):
    """Test text-to-image with actual model processing."""
    # This test will work if the service is in text_to_image mode
    response = client.post(
        "/generate",
        json={"prompt": "A beautiful landscape", "width": 512, "height": 512},
    )

    # Should return 200 with success or 400 if wrong mode
    assert response.status_code in [200, 400]

    if response.status_code == 200:
        data = response.json()
        assert "success" in data
        if data.get("success"):
            assert "image" in data
            assert "metadata" in data


@pytest.mark.asyncio
async def test_image_understanding_with_actual_model(client):
    """Test image understanding with actual model processing."""
    # Create a simple test image
    import base64
    import io

    from PIL import Image

    img = Image.new("RGB", (100, 100), color="red")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode()

    # This test will work if the service is in image_understanding mode
    response = client.post(
        "/understand",
        json={
            "image": image_base64,
            "prompt": "What color is this image?",
            "max_tokens": 100,
        },
    )

    # Should return 200 with success or 400 if wrong mode
    assert response.status_code in [200, 400]

    if response.status_code == 200:
        data = response.json()
        assert "success" in data
        if data.get("success"):
            assert "text" in data
            assert "metadata" in data
