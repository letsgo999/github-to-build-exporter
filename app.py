import streamlit as st
import os
import shutil
from git import Repo
from pathlib import Path

# --- 설정 및 상수 ---
EXCLUDE_DIRS = {'.git', '.github', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build', '.next'}
EXCLUDE_FILES = {'.gitignore', 'package-lock.json', 'yarn.lock', 'poetry.lock', '.DS_Store'}
ALLOWED_EXTENSIONS = {'.py', '.js', '.jsx', '.ts', '.tsx', '.html', '.css', '.json', '.md', '.txt', '.yaml', '.yml'}

def get_project_tree(root_path, indent=""):
    """폴더 구조를 텍스트 트리 형태로 생성"""
    tree_str = ""
    paths = sorted(Path(root_path).iterdir(), key=lambda x: (x.is_file(), x.name))
    
    for i, path in enumerate(paths):
        if path.is_dir() and path.name in EXCLUDE_DIRS:
            continue
        if path.is_file() and (path.name in EXCLUDE_FILES or path.suffix not in ALLOWED_EXTENSIONS):
            continue
            
        is_last = (i == len(paths) - 1)
        marker = "└── " if is_last else "├── "
        tree_str += f"{indent}{marker}{path.name}\n"
        
        if path.is_dir():
            new_indent = indent + ("    " if is_last else "│   ")
            tree_str += get_project_tree(path, new_indent)
            
    return tree_str

def bundle_codes(root_path):
    """모든 소스 코드를 하나의 텍스트로 병합"""
    bundle_text = ""
    for root, dirs, files in os.walk(root_path):
        # 제외 폴더 필터링
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for file in files:
            if file in EXCLUDE_FILES or Path(file).suffix not in ALLOWED_EXTENSIONS:
                continue
                
            file_path = os.path.join(root, file)
            relative_path = os.path.relpath(file_path, root_path)
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    bundle_text += f"\n\n{'='*50}\n"
                    bundle_text += f"FILE PATH: {relative_path}\n"
                    bundle_text += f"{'='*50}\n\n"
                    bundle_text += content
            except Exception as e:
                bundle_text += f"\n[Error reading {relative_path}: {e}]\n"
                
    return bundle_text

# --- 스트림릿 GUI ---
st.set_page_config(page_title="GitHub to AI Studio Context", page_icon="🚀")
st.title("📂 GitHub Repo to AI Context Tool")
st.markdown("""
깃허브 저장소 주소를 입력하면, AI가 프로젝트 구조를 한눈에 파악할 수 있도록 **트리 구조와 소스 코드**를 하나의 파일로 합쳐줍니다.
""")

repo_url = st.text_input("GitHub Repository URL", placeholder="https://github.com/username/repo")
temp_dir = "./temp_repo"

if st.button("컨텍스트 파일 생성 시작"):
    if repo_url:
        try:
            # 1. 기존 임시 폴더 삭제
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            
            # 2. 저장소 클론
            with st.spinner('저장소를 불러오는 중...'):
                Repo.clone_from(repo_url, temp_dir)
            
            # 3. 트리 구조 생성
            st.subheader("Project Structure")
            tree_structure = get_project_tree(temp_dir)
            st.code(tree_structure, language="text")
            
            # 4. 전체 코드 병합
            with st.spinner('코드를 병합하는 중...'):
                all_code = bundle_codes(temp_dir)
                
            # 5. 최종 컨텍스트 구성
            final_context = f"PROJECT STRUCTURE:\n{tree_structure}\n\n{'#'*80}\nSOURCE CODE CONTENT\n{'#'*80}\n{all_code}"
            
            # 6. 다운로드 버튼 제공
            st.success("✅ 컨텍스트 생성 완료!")
            st.download_button(
                label="AI 스튜디오 업로드용 파일 다운로드",
                data=final_context,
                file_name="project_context.txt",
                mime="text/plain"
            )
            
            # 7. AI 스튜디오 가이드
            st.info("💡 **사용 방법:** 다운로드된 `project_context.txt` 파일을 구글 AI 스튜디오 채팅창의 'Add File'로 업로드하거나 내용을 복사해서 붙여넣으세요.")

        except Exception as e:
            st.error(f"오류 발생: {e}")
        finally:
            # 정리 (선택 사항: 디버깅을 위해 유지하거나 삭제)
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
    else:
        st.warning("URL을 입력해 주세요.")
