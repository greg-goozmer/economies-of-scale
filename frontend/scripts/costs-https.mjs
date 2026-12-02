import { spawn } from 'node:child_process';
const child = spawn(process.execPath, ['node_modules/vite/bin/vite.js'], { stdio: 'inherit', env: { ...process.env, COSTS_HTTPS: '1' } });
child.on('exit', code => process.exit(code ?? 1));
