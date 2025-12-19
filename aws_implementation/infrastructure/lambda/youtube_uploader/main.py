import logging
import os
import google.oauth2.credentials
import google_auth_httplib2
import googleapiclient.discovery
import googleapiclient.errors
from googleapiclient.http import MediaFileUpload

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

class YouTubeUploader:
    def __init__(self, client_id, client_secret, refresh_token):
        self.creds = google.oauth2.credentials.Credentials(
            None, # access_token (will be refreshed)
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret
        )
        self.youtube = self._get_authenticated_service()

    def _get_authenticated_service(self):
        return googleapiclient.discovery.build("youtube", "v3", credentials=self.creds)

    def upload_video(self, video_path, title, description, privacy="public", category_id="22", tags=[]):
        """
        Uploads a video to YouTube.
        """
        logger.info(f"Starting upload for: {title}")
        
        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": category_id
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False
            }
        }

        # MediaFileUpload handles the file upload
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True)

        try:
            request = self.youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media
            )
            
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    logger.info(f"Uploaded {int(status.progress() * 100)}%")

            logger.info("Upload Complete!")
            if "id" in response:
                video_id = response['id']
                logger.info(f"✅ Upload success! Video ID: {video_id}")
                return video_id
            else:
                raise Exception(f"Unexpected response from YouTube: {response}")

        except googleapiclient.errors.HttpError as e:
            logger.error(f"An HTTP error occurred: {e.resp.status} {e.content}")
            raise
        except Exception as e:
            logger.error(f"An error occurred during upload: {e}")
            raise

    def close(self):
        # No session cleanup needed for API client
        pass
