// GitHub Pages serves 404.html for unknown paths; a copy of index.html makes client-side routes work on reload.
import { copyFileSync } from 'node:fs'
copyFileSync('dist/index.html', 'dist/404.html')
console.log('dist/404.html written')
