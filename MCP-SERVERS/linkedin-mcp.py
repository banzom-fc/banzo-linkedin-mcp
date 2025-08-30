
import os
import requests
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

# Validate required environment variables
REQUIRED_ENV_VARS = ["LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET", "LINKEDIN_ACCESS_TOKEN"]
missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
if missing_vars:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing_vars)}. Please set them in your .env file or environment.")

mcp = FastMCP(
    name="linkedin-mcp-banzo",
    description="MCP Server for LinkedIn operations (create post, image post, profile, validate credentials)",
)

@mcp.tool(name="create_linkedin_post")
async def create_linkedin_post(text: str, visibility: str = "PUBLIC") -> str:
    """
    Create a text-only LinkedIn post.
    Args:
        text (str): The text content of the post.
        visibility (str): Post visibility (PUBLIC or CONNECTIONS). Default is PUBLIC.
    Returns:
        str: Result message from LinkedIn API.
    """
    access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0"
    }
    # Get user URN
    try:
        me_resp = requests.get("https://api.linkedin.com/v2/me", headers=headers, timeout=10)
        me_resp.raise_for_status()
        user_id = me_resp.json().get("id")
        author_urn = f"urn:li:person:{user_id}"
    except Exception as e:
        return f"Failed to get user ID: {str(e)}"

    post_data = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        }
    }
    try:
        resp = requests.post("https://api.linkedin.com/v2/ugcPosts", headers=headers, json=post_data, timeout=10)
        if resp.status_code == 201:
            post_id = resp.json().get("id", "unknown")
            return f"LinkedIn post created successfully!\nPost ID: {post_id}\nStatus: success"
        else:
            return f"Failed to create post. Status: {resp.status_code}, Response: {resp.text}"
    except Exception as e:
        return f"Error creating LinkedIn post: {str(e)}"

@mcp.tool(name="create_linkedin_image_post")
async def create_linkedin_image_post(text: str, image_url: str, visibility: str = "PUBLIC") -> str:
    """
    Create a LinkedIn post with an image.
    Args:
        text (str): The text content of the post.
        image_url (str): URL of the image to include.
        visibility (str): Post visibility (PUBLIC or CONNECTIONS). Default is PUBLIC.
    Returns:
        str: Result message from LinkedIn API.
    """
    access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0"
    }
    # Get user URN
    try:
        me_resp = requests.get("https://api.linkedin.com/v2/me", headers=headers, timeout=10)
        me_resp.raise_for_status()
        user_id = me_resp.json().get("id")
        author_urn = f"urn:li:person:{user_id}"
    except Exception as e:
        return f"Failed to get user ID: {str(e)}"

    post_data = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "IMAGE",
                "media": [
                    {
                        "status": "READY",
                        "description": {"text": "Image shared via LinkedIn MCP"},
                        "media": image_url,
                        "title": {"text": "LinkedIn MCP Image"}
                    }
                ]
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        }
    }
    try:
        resp = requests.post("https://api.linkedin.com/v2/ugcPosts", headers=headers, json=post_data, timeout=10)
        if resp.status_code == 201:
            post_id = resp.json().get("id", "unknown")
            return f"LinkedIn image post created successfully!\nPost ID: {post_id}\nStatus: success"
        else:
            return f"Failed to create image post. Status: {resp.status_code}, Response: {resp.text}"
    except Exception as e:
        return f"Error creating LinkedIn image post: {str(e)}"


@mcp.tool(name="get_linkedin_profile")
async def get_linkedin_profile() -> str:
    """
    Get the authenticated user's LinkedIn profile information.
    Returns:
        str: Profile information as a string.
    """
    access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Restli-Protocol-Version": "2.0.0"
    }
    try:
        resp = requests.get("https://api.linkedin.com/v2/me", headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            profile_str = f"LinkedIn Profile:\nID: {data.get('id')}\nFirst Name: {data.get('firstName', {}).get('localized', {}).get('en_US', '')}\nLast Name: {data.get('lastName', {}).get('localized', {}).get('en_US', '')}"
            return profile_str
        else:
            return f"Failed to get profile. Status: {resp.status_code}, Response: {resp.text}"
    except Exception as e:
        return f"Error getting LinkedIn profile: {str(e)}"


@mcp.tool(name="validate_linkedin_credentials", description="Validate that LinkedIn credentials are working")
async def validate_linkedin_credentials() -> str:
    """
    Validate that LinkedIn credentials are working by making a test API call.
    Returns:
        str: Validation result message.
    """
    access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Restli-Protocol-Version": "2.0.0"
    }
    try:
        # Try to get the user's profile as a validation step
        resp = requests.get("https://api.linkedin.com/v2/me", headers=headers, timeout=10)
        if resp.status_code == 200:
            return "LinkedIn credentials are valid and ready to use!"
        else:
            return f"LinkedIn credentials validation failed. Status: {resp.status_code}, Response: {resp.text}"
    except Exception as e:
        return f"LinkedIn credentials validation failed. Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
