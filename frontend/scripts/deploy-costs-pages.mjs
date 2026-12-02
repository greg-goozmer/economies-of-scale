import { mkdtemp, cp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
// Dedicated generated branch; the source branches are never overwritten.
const dir = await mkdtemp(join(tmpdir(), 'costs-pages-'));
await cp('dist', dir, { recursive: true });
const git = (...args) => execFileSync('git', args, { cwd: dir, stdio: 'inherit' });
git('init', '-b', 'gh-pages');
git('config', 'user.name', 'greg-goozmer');
git('config', 'user.email', 'greg-goozmer@users.noreply.github.com');
git('add', '.');
git('commit', '-m', 'Deploy Masshtab LR7 PWA demo');
git('remote', 'add', 'origin', 'https://github.com/greg-goozmer/economies-of-scale-frontend.git');
git('push', '--force', 'origin', 'gh-pages');
