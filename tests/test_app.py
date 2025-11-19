import pytest
from app import app as flask_app
import time
from unittest.mock import patch

# Pytest fixture to set up the Flask test client
@pytest.fixture
def app():
    # Set up any necessary test configurations
    flask_app.config.update({
        "TESTING": True,
    })
    # Make cooldown time shorter for faster tests
    flask_app.config["COOLDOWN_SECONDS"] = 2
    yield flask_app

@pytest.fixture
def client(app):
    return app.test_client()

# Test 1: Check if the main page loads successfully
def test_index(client):
    """
    Tests if the index page ('/') returns a 200 OK status code.
    This confirms the app is running and the main route is correctly configured.
    """
    response = client.get('/')
    assert response.status_code == 200
    assert b"YouTube Downloader" in response.data # Check for a title or specific text

# Test 2: Check the video info endpoint with a valid URL (mocked)
@patch('app.yt_dlp.YoutubeDL')
def test_get_video_info_success(mock_youtube_dl, client):
    """
    Tests the /api/video-info endpoint.
    Mocks the yt-dlp library to simulate a successful API call
    and ensures the backend processes and returns the correct JSON structure.
    """
    # Configure the mock to return a sample video info dictionary
    mock_instance = mock_youtube_dl.return_value.__enter__.return_value
    mock_instance.extract_info.return_value = {
        'title': 'Test Video',
        'thumbnail': 'http://example.com/thumb.jpg',
        'duration': 60,
        'uploader': 'Test Channel',
        'formats': [{'height': 720, 'format_id': '1'}]
    }

    response = client.post('/api/video-info', json={'url': 'https://www.youtube.com/watch?v=test'})
    
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['title'] == 'Test Video'
    assert json_data['uploader'] == 'Test Channel'
    assert len(json_data['formats']) > 0

# Test 3: Check the video info endpoint with a missing URL
def test_get_video_info_no_url(client):
    """
    Tests if the /api/video-info endpoint returns a 400 Bad Request
    when the URL is not provided in the request.
    """
    response = client.post('/api/video-info', json={})
    assert response.status_code == 400
    assert 'URL não fornecida' in response.get_json()['error']

# Test 4: Check rate limiting on the download endpoint (mocked)
@patch('app.yt_dlp.YoutubeDL')
def test_download_rate_limiting(mock_youtube_dl, client):
    """
    Tests the rate limiting feature specified in ARCHITECTURE.md.
    Mocks the download process and sends two requests in quick succession
    to ensure the second one is blocked with a 429 Too Many Requests error.
    """
    # Mock the download call to return a dummy success
    mock_instance = mock_youtube_dl.return_value.__enter__.return_value
    mock_instance.extract_info.return_value = {'title': 'test'}

    # This is a bit tricky as we are testing a global var.
    # A better approach would be to use Flask's app.config, but for this test, we'll patch it.
    with patch('app.last_download_time', 0):
        # First request should be successful
        response1 = client.post('/api/download', json={'url': 'https://www.youtube.com/watch?v=test', 'format': 'audio'})
        # This assertion depends on the mock setup. Let's assume it finds a file.
        # A more robust test would mock the file system as well.
        assert response1.status_code == 200

        # Second request immediately after should be blocked
        response2 = client.post('/api/download', json={'url': 'https://www.youtube.com/watch?v=test', 'format': 'audio'})
        assert response2.status_code == 429
        assert 'Aguarde' in response2.get_json()['error']

        # Third request after the cooldown period should succeed
        time.sleep(flask_app.config["COOLDOWN_SECONDS"])
        response3 = client.post('/api/download', json={'url': 'https://www.youtube.com/watch?v=test', 'format': 'audio'})
        assert response3.status_code == 200
