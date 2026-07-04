<template>
  <router-view />
</template>

<style>
:root {
  --color-gold: #e6b868;
  --color-gold-light: #e1b264;
  --color-gold-border: #d4b07c;
  --color-gold-dark: #cfa86b;
  --color-brown: #834920;
  --color-brown-light: #8c531d;
  --color-brown-dark: #5c3e2b;
  --color-cream: #fff9e8;
  --color-cream-light: #fffdf9;
  --color-dark-brown: #694c34;
  --color-bg: #f5f2e9;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: "Microsoft YaHei", sans-serif;
  background: var(--color-bg);
  color: var(--color-brown-dark);
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-thumb { background: var(--color-gold-dark); border-radius: 3px; }
</style>
