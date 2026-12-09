import requests
from urllib.parse import urlparse
from state import PostState
class GitHubReader:
    def read_github_repository(self,repo_url: str):

        parsed_url = urlparse(repo_url)

        parts = parsed_url.path.strip("/").split("/")

        if parsed_url.netloc.lower() != "github.com" or len(parts) < 2:
            raise ValueError("Provide a valid GitHub repository URL")

        owner, repo = parts[0], parts[1].removesuffix(".git")

        api_url = f"https://api.github.com/repos/{owner}/{repo}"

        # Get repository information
        repo_response = requests.get(api_url, timeout=20)
        repo_response.raise_for_status()

        repo_data = repo_response.json()
        branch = repo_data["default_branch"]

        # Get repository file tree
        tree_url = f"{api_url}/git/trees/{branch}?recursive=1"

        tree_response = requests.get(tree_url, timeout=20)
        tree_response.raise_for_status()

        files = tree_response.json()["tree"]

        # Select README and relevant Python files
        selected_files = [
            file for file in files
            if file["type"] == "blob"
               and (
                       file["path"].lower().startswith("readme")
                       or (
                               file["path"].endswith(".py")
                               and "test" not in file["path"].lower()
                       )
               )
        ]

        project_context = []

        for file in selected_files[:15]:

            raw_url = (
                f"https://raw.githubusercontent.com/"
                f"{owner}/{repo}/{branch}/{file['path']}"
            )

            response = requests.get(raw_url, timeout=20)

            if response.ok:
                project_context.append(
                    f"\nFILE: {file['path']}\n"
                    f"{response.text[:8000]}"
                )

        return "\n".join(project_context)

    def fetch_project_node(self,state: PostState):

        links = state.get("links", [])

        # No links provided
        if not links:
            return {
                "project_details": ""
            }

        project_details = []

        for link in links:

            # Only process GitHub links
            if "github.com" not in link.lower():
                continue

            try:
                details = self.read_github_repository(link)

                project_details.append(details)

            except Exception as e:
                print(f"Could not fetch {link}: {e}")

        return {
            "project_details": "\n".join(project_details)
        }
