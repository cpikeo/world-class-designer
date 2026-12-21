#!/usr/bin/env node
// 维护者工具（可选，运行时不需要）。用法：node scripts/check-refs.mjs [技能根目录]
// 检查：frontmatter｜每个 reference 都在 SKILL.md 第 7 节有入口｜全部 `NN`「章节名」引用精确匹配真实标题｜
//       “第 N 节”引用落在 1–11 且节号连续｜标题重名（取读命令只取首个命中）｜README/references 不写版本号。
// 退出码：有 ERROR 时为 1。只检查引用与结构完整性，不证明设计质量（SKILL.md 第 10 节“四种质量证据互不替代”）。
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(process.argv[2] || '.');
const read = (p) => fs.readFileSync(path.join(root, p), 'utf8');
const errors = [];
const warns = [];
const err = (m) => errors.push(m);
const warn = (m) => warns.push(m);

if (!fs.existsSync(path.join(root, 'SKILL.md'))) { console.error('找不到 SKILL.md：' + root); process.exit(2); }
const skill = read('SKILL.md');
const refFiles = fs.readdirSync(path.join(root, 'references')).filter((f) => /^\d\d-.*\.md$/.test(f)).sort();

// 1. frontmatter
const fm = skill.match(/^---\n([\s\S]*?)\n---/);
if (!fm) err('SKILL.md 缺少 frontmatter');
else {
  for (const k of ['name:', 'description:', 'license:', 'compatibility:', 'version:']) {
    if (!fm[1].includes(k)) err(`frontmatter 缺少 ${k}`);
  }
  if (!/name:\s*world-class-designer/.test(fm[1])) err('frontmatter name 应为 world-class-designer');
}
const version = (skill.match(/version:\s*"([^"]+)"/) || [])[1];

// 2. 标题索引（去掉“一、”“01｜”之外的序号前缀仅用于编号；精确匹配以去中文序号后的全文为准）
const strip = (t) => t.replace(/^[一二三四五六七八九十]+、/, '').trim();
const titles = {};
const dup = [];
for (const f of refFiles) {
  const n = f.slice(0, 2);
  titles[n] = [];
  for (const l of read('references/' + f).split('\n')) {
    const m = l.match(/^#{1,4}\s+(.*?)\s*$/);
    if (!m) continue;
    const t = strip(m[1]);
    if (titles[n].includes(t)) dup.push(`${f}: 标题重名「${t}」`);
    titles[n].push(t);
  }
}
dup.forEach((d) => warn(d));

// 3. 每个 reference 在第 7 节有入口
const sec7 = (skill.split(/^## 7\./m)[1] || '').split(/^## 8\./m)[0];
for (const f of refFiles) {
  const n = f.slice(0, 2);
  if (!sec7.includes('`' + n + '`')) err(`${f} 在 SKILL.md 第 7 节没有入口`);
}

// 4. 章节引用
const docs = [['SKILL.md', skill], ['README.md', fs.existsSync(path.join(root, 'README.md')) ? read('README.md') : ''],
  ...refFiles.map((f) => ['references/' + f, read('references/' + f)])];
let total = 0;
for (const [f, t] of docs) {
  const re = /`(\d\d)`「([^」]+)」/g;
  let m;
  while ((m = re.exec(t))) {
    total++;
    const [, n, name] = m;
    if (!titles[n]) { err(`${f}: 引用了不存在的文件 ${n}「${name}」`); continue; }
    if (!titles[n].includes(name)) {
      const near = titles[n].find((x) => x.includes(name));
      (near ? warn : err)(`${f}: ${near ? '非精确匹配' : '断链'} ${n}「${name}」${near ? ' ≈ 「' + near + '」' : ''}`);
    }
  }
  // 裸文件号引用（`NN` 后不跟「），确认文件存在
  const bare = /`(\d\d)`(?!「)/g;
  while ((m = bare.exec(t))) if (!titles[m[1]] && Number(m[1]) <= 30) warn(`${f}: 裸引用 \`${m[1]}\` 没有对应文件`);
}

// 5. 第 N 节
const secNums = [...skill.matchAll(/^## (\d+)\./gm)].map((m) => Number(m[1]));
if (secNums.join() !== secNums.map((_, i) => i + 1).join()) err('SKILL.md 节号不连续：' + secNums.join(','));
for (const [f, t] of docs) {
  for (const m of t.matchAll(/第\s*(\d+)\s*节/g)) {
    const n = Number(m[1]);
    if (f.startsWith('references/') || f === 'README.md') if (n < 1 || n > secNums.length) err(`${f}: “第 ${n} 节”超出范围`);
  }
}

// 6. 版本号只在 SKILL.md frontmatter
for (const [f, t] of docs.filter(([f]) => f !== 'SKILL.md')) {
  // 只抓“本技能版本号”写法；WCAG 成功标准号（如 1.4.3）与条款号不算
  if (/\bv\d+\.\d+\.\d+\b|(?:技能|本包|当前)版本[^。\n]{0,6}\d+\.\d+\.\d+/.test(t)) warn(`${f}: 疑似写了技能版本号（版本号唯一来源是 SKILL.md frontmatter）`);
}

// 7. 报告
const sizes = docs.map(([f, t]) => `${f.padEnd(44)} ${Buffer.byteLength(t, 'utf8')} B`);
console.log(`world-class-designer ${version || '?'}｜文件 ${docs.length}｜章节引用 ${total}`);
console.log(sizes.join('\n'));
if (warns.length) console.log('\nWARN\n' + warns.map((w) => ' - ' + w).join('\n'));
if (errors.length) { console.log('\nERROR\n' + errors.map((e) => ' - ' + e).join('\n')); process.exit(1); }
console.log('\nOK：引用与结构检查通过（只证明知识完整性，不证明执行有效性或作品质量）。');
