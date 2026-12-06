import { createTheme } from '@mantine/core';

// Цвета карточек взяла с референса (мягкая тёмная тема с цветными карточками).
// В хлд про дизайн ничего нет, так что это наше решение, и менять его лучше вместе с Шеллером,
// потому что тема общая на весь фронт.
export const palette = {
  lime: '#cfdc8a',
  yellow: '#f9c95b',
  red: '#e8574f',
  grey: '#d9dad3',
  card: '#2a2a2a',
  cardSoft: '#333333',
  // Текст на цветных карточках всегда тёмный: белый на жёлтом и лаймовом не читается.
  onColor: '#1b1b1b',
};

// Брейкпоинты у Mantine стандартные (576 / 768 / 992 / 1200 / 1408), их хватает на 360–1920 px (NF_Usab_2).
// Свой жёлтый оттенок для кнопок и акцентов. Стандартный жёлтый Mantine в тёмной теме получался оранжевым,
// а нам нужен тот же цвет, что и у карточек (palette.yellow). Основной оттенок стоит на позиции 5.
const accent = ['#fff8e1', '#fdeeb8', '#fbe28f', '#fad870', '#f9d062', '#f9c95b', '#efb93f', '#d9a02a', '#b97f17', '#8f5f0c'] as const;

export const theme = createTheme({
  primaryColor: 'accent',
  primaryShade: { light: 5, dark: 5 },
  // Текст на светлых кнопках автоматически делается тёмным, иначе белое на жёлтом не читается.
  autoContrast: true,
  defaultRadius: 'xl',
  // Manrope — бесплатный шрифт, в нём есть кириллица (у шрифтов из референса её может не быть).
  fontFamily: 'Manrope Variable, system-ui, sans-serif',
  headings: { fontFamily: 'Manrope Variable, system-ui, sans-serif', fontWeight: '800' },
  colors: {
    accent,
    // Чуть темнее стандартной тёмной палитры Mantine, чтобы цветные карточки выделялись сильнее.
    dark: ['#d5d7e0', '#acaebf', '#8c8fa3', '#666980', '#4d4f66', '#34354a', '#2a2a2a', '#1f1f1f', '#171717', '#0e0e0e'],
  },
});
