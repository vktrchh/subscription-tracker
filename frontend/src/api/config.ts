// Один переключатель между моками и настоящим бэком.
// По умолчанию работаем на моках. Чтобы пойти в настоящий API, надо запустить с VITE_USE_MOCKS=false
// (например, в frontend/.env.local написать VITE_USE_MOCKS=false) и перезапустить npm run dev.
// моментик: когда бэк будет готов целиком (логин, /summary, /forecast, /calendar, общие подписки),
// поменять значение по умолчанию на «без моков» и удалить папку src/mocks.
export const USE_MOCKS = import.meta.env.VITE_USE_MOCKS !== 'false';
