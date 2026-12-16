// Static hosts serve a folder's index.html. A copy of index.html per route lets direct links load with HTTP 200;
// 404.html catches every other path so client-side routing still shows the not-found page.
import { copyFileSync, mkdirSync } from 'node:fs'

const ROUTES = ['case-study', 'flow-lab', 'portfolio', 'governance', 'toolkit', 'about']

for (const route of ROUTES) {
  mkdirSync(`dist/${route}`, { recursive: true })
  copyFileSync('dist/index.html', `dist/${route}/index.html`)
}
copyFileSync('dist/index.html', 'dist/404.html')
console.log(`dist/404.html and ${ROUTES.length} route pages written`)
