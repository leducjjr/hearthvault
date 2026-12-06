// Checks the Markdown renderer in web/app.js. Run: node tests/markdown_test.js
'use strict';
const path = require('path');
const { md } = require(path.join(__dirname, '..', 'web', 'app.js'));
let failed = 0;
function check(name, src, ...wants) {
  const out = md(src);
  for (const w of wants) {
    const ok = w instanceof RegExp ? w.test(out) : out.includes(w);
    if (!ok) { failed++; console.log(`FAIL ${name}: expected ${w}\n  got: ${out}`); }
  }
}
function absent(name, src, ...nots) {
  const out = md(src);
  for (const n of nots) if (out.includes(n)) { failed++; console.log(`FAIL ${name}: should not contain ${n}\n  got: ${out}`); }
}
check('paragraph', 'Hello world', '<p>Hello world</p>');
check('line breaks', 'a\nb', '<p>a<br>b</p>');
check('bold/italic', '**b** and *i* and _u_ and ~~s~~', '<strong>b</strong>', '<em>i</em>', '<em>u</em>', '<del>s</del>');
check('snake_case kept', 'call my_func_name now', 'my_func_name');
check('star math kept', '2 * 3 * 4', '2 * 3 * 4');
check('inline code', 'use `a < b` here', '<code>a &lt; b</code>');
check('code inside stays raw', '`**not bold**`', '<code>**not bold**</code>');
check('fence', '```python\nx = 1 < 2\n```', 'class="code"', '<span>python</span>', 'x = 1 &lt; 2');
check('unclosed fence while streaming', '```js\nlet a', 'let a');
check('headings', '# One\n### Three', '<h1>One</h1>', '<h3>Three</h3>');
check('bullets', '- a\n- b', '<ul><li>a</li><li>b</li></ul>');
check('ordered start', '3. c\n4. d', '<ol start="3">');
check('nested', '- a\n  - a1\n  - a2\n- b', /<li>a<ul><li>a1<\/li><li>a2<\/li><\/ul><\/li><li>b<\/li>/);
check('list with blank lines', '1. one\n\n2. two', /<ol><li>one<\/li><li>two<\/li><\/ol>/);
check('list after paragraph', 'Intro:\n- x\n- y', '<p>Intro:</p><ul>');
check('quote', '> said\n> more', '<blockquote><p>said<br>more</p></blockquote>');
check('table', '| A | B |\n|---|--:|\n| 1 | 2 |', '<table>', '<th>A</th>', 'style="text-align:right"', '<td>1</td>');
check('hr', 'a\n\n---\n\nb', '<hr>');
check('link', '[site](https://example.com)', '<a href="https://example.com" target="_blank" rel="noopener noreferrer">site</a>');
check('bare url', 'see https://example.com/a?b=1&c=2.', 'href="https://example.com/a?b=1&amp;c=2"', '</a>.');
check('picture becomes link', '![cat](https://x.org/c.png)', 'Picture: cat', 'href="https://x.org/c.png"');
absent('no img tag', '![cat](https://x.org/c.png)', '<img');
absent('html escaped', '<script>alert(1)</script><img src=x onerror=alert(1)>', '<script', '<img');
absent('js link blocked', '[x](javascript:alert(1))', 'href="javascript');
absent('attr break', '[x](https://a.com/"onmouseover="alert(1))', '"onmouseover="');
check('escaped pipe in table', '| a \\| b | c |\n|---|---|\n| 1 | 2 |', '<th>a | b</th>');
if (failed) { console.log(`${failed} markdown check(s) failed`); process.exit(1); }
console.log('markdown: all checks passed');
