import { createTheme } from '@mantine/core';

// Базовая тема. Брейкпоинты Mantine (xs 576 / sm 768 / md 992 / lg 1200 / xl 1408)
// покрывают диапазон 360–1920 px из NF_Usab_2: на 360 px работает мобильная раскладка.
export const theme = createTheme({
  primaryColor: 'blue',
  defaultRadius: 'md',
});
