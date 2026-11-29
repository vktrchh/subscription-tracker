import { createTheme } from '@mantine/core';

// Тема пока самая базовая, в хлд про дизайн ничего нет.
// Отдельно про ширину: брейкпоинты у Mantine стандартные (576 / 768 / 992 / 1200 / 1408),
// их хватает, чтобы закрыть 360–1920 px из NF_Usab_2. На 360 просто включается мобильная раскладка.
export const theme = createTheme({
  primaryColor: 'blue',
  defaultRadius: 'md',
});
