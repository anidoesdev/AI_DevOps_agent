from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from github import Auth,Github,GithubException
from dotenv import load_dotenv
from git import Repo
import tempfile
import os
import shutil
import json
import asyncio
import stat
from backend.model import working_llm

def remove_readonly(func,path,excinfo):
    os.chmod(path, stat.S_IWRITE)
    func(path)


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_methods=["*"],
    allow_headers = ["*"],
)

load_dotenv()
auth = Auth.Token(os.getenv("GitHub_Token"))
g = Github(auth=auth)

class RepoRequest(BaseModel):
    repo_url: str
    
def prompt_message(content):
    message = f"You are an automated code fixer. Return ONLY the raw, corrected code. Do not include markdown formatting like backticks (```). Do not include explanations, steps, or test cases. Your entire output must be valid, executable code. {content}"
    return message

# class customException(GithubException):
#     def __init__(self, name:str):
#         self.name = name

# @app.exception_handler(customException)
# async def exception_private_URL():
    # raise f"Error: Cannot acces this repository. Its is private or misspelled?"

@app.get("/")
def home():
    return {"message":"AI Agent Backend is Running"}

@app.post("/fix-repo")
async def fix_repo_endpoint(request: RepoRequest):
    temp_dir = None
    async def event_generator():
        
        repo_url = request.repo_url
        
        try:
            clean_url = repo_url.strip().rstrip("/").replace(".git","")
            parts = clean_url.split("/")
            if len(parts) < 2:
                yield f"data: {json.dumps({'error':'Invalid URL Format. please provide a full GitHub link.'})}\n\n"
                return
            dynamic_repo_name = f"{parts[-2]}/{parts[-1]}"
            yield f"data: {json.dumps({'log':'Connecting to GitHub...'})}\n\n"
            print(f"Targeting repository: {dynamic_repo_name}")
            try:
                repo = g.get_repo(dynamic_repo_name)
            except GithubException as ge:
                error_msg = "Repo not found or Access Denied. Check your URL and Token permissions."
                yield f"data: {json.dumps({'error':error_msg})}\n\n"
                # raise customException()
                return
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid Github Url or Repository")
        
        temp_dir = tempfile.mkdtemp(dir=os.getcwd())
        
        try:
            main_branch = repo.get_branch("main")
            new_branch_name = "ai_corrected"
            try:
                repo.create_git_ref(ref=f"refs/heads/{new_branch_name}", sha=main_branch.commit.sha)
                print("Created new branch")
            except Exception as e:
                print(f"Branch '{new_branch_name}' already exists or error: {e}")

            print("Cloning the repo")
            yield f"data: {json.dumps({'log':'Cloning repository into temporary directory...'})}\n\n"
            cloned_repo = Repo.clone_from(repo_url,temp_dir)
            # cloned_repo = repo.clone_url
            print("Clone complete")
            made_changes = False
            for root, dirs, files in os.walk(temp_dir):
                if '.git' in root:
                    continue
                for file_name in files:
                    if file_name.endswith((".py",".js",".cpp")):
                        yield f"data: {json.dumps({'log':f'Analyzing {file_name} with LLM...'})}\n\n"
                        local_file_path = os.path.join(root,file_name) # to get absolute path
                        relative_path = os.path.relpath(local_file_path,temp_dir)
                        github_path = relative_path.replace("\\","/")
                        
                        print(f"Scanning: {github_path}")
                        
                        with open(local_file_path,'r+',encoding="utf-8") as fhr:
                            file_content = fhr.read()
                            if not file_content.strip():
                                continue
                            github_file = repo.get_contents(github_path,ref="main")
                            output = working_llm(prompt_message(file_content))
                            repo.update_file(
                                path=github_path,
                                message=f"Automated fix",
                                content=output,
                                sha=github_file.sha,
                                branch=new_branch_name,
                            )
                            print("Successfully updated")
                            made_changes = True
            if made_changes:
                print("Creating Pull request...")
                pr = repo.create_pull(
                    title="AI Automated Architecture Review & Fixes",
                    body="This PR was automatically generated by AI DevOps Agent.",
                    head=new_branch_name,
                    base="main"
                )
                yield f"data: {json.dumps({'log':'Success! Pull Request created.','pr_url':pr.html_url})}\n\n"
                # return {"status":"success","pr_url":pr.html_url}
            # else:
            #     return {"status":"no_changes","message":"No python files found to fix."}
        
        except Exception as e:
            print(f"Error: {e}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            # raise HTTPException(status_code=500, detail=str(e))
        finally:
            if temp_dir and os.path.exists(temp_dir):
                print("Cleaning up temporary directory")
                shutil.rmtree(temp_dir,onerror=remove_readonly)
                print("cleanup successfull")
    return StreamingResponse(event_generator(),media_type="text/event-stream")   
        
    


