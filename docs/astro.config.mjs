import { defineConfig } from 'astro/config'
import starlight from '@astrojs/starlight'
import shiki from './src/grammar.mjs'

export default defineConfig({
  site: 'https://ks250206.github.io',
  base: process.env.SHIKI_BASE || '/',
  trailingSlash: 'always',
  integrations: [
    starlight({
      title: 'Zairyo',
      defaultLocale: 'root',
      routeMiddleware: './src/route-middleware.ts',
      components: { LanguageSelect: './src/LanguageSelect.astro' },
      locales: {
        root: { label: '日本語', lang: 'ja' },
        en: { label: 'English', lang: 'en' },
      },
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/ks250206/zairyo' }],
      customCss: ['./src/styles/theme.css'],
      expressiveCode: { shiki: { langs: [shiki] } },
      sidebar: [
        { label: '使い方', translations: { en: 'Guide' },
          items: ['guide/start', 'guide/materials', 'guide/battery', 'guide/atomistic', 'guide/calphad', 'guide/phasefield', 'guide/kinetics', 'guide/reliability', 'guide/texture', 'guide/pressure', 'guide/plot'] },
        { label: 'API リファレンス', translations: { en: 'API reference' },
          items: [
            { label: 'zairyo', collapsed: false, items: [{ autogenerate: { directory: 'reference/zairyo', collapsed: true } }] },
          ] },
      ],
    }),
  ],
})
