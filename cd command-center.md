cd command-center
git init
git branch -M main
git remote add origin https://github.com/DongWooYun/command-center.git
git pull origin main --rebase
git add .
git commit -m "feat: 사령탑1 초기 파일 및 문서 업로드"
git push -u origin main