export const ru = {
  app: {
    title: 'Трекер подписок',
  },
  nav: {
    dashboard: 'Обзор',
    subscriptions: 'Подписки',
    shared: 'Общие подписки',
    reports: 'Отчёты',
    settings: 'Настройки',
  },
  errors: {
    notFound: 'Страница не найдена',
  },
  settings: {
    title: 'Настройки',
    notifications: {
      title: 'Настройки уведомлений',
      toggleLabel: 'Напоминать о предстоящих списаниях',
      saveButton: 'Сохранить изменения',
      saveSuccess: 'Настройки успешно сохранены!',
      saveError: 'Не удалось сохранить настройки. Попробуйте еще раз.',
      loadError: 'Не удалось загрузить текущие настройки.',
      alertSuccess: 'Успех',
      alertError: 'Ошибка',
    },
  },
  subscriptions: {
    title: 'Подписки',
    addButton: 'Добавить подписку',
    searchPlaceholder: 'Поиск по названию...',
    filterStatus: 'Фильтр по статусу',
    filterCurrency: 'Фильтр по валюте',
    table: {
      name: 'Название',
      cost: 'Стоимость',
      period: 'Период',
      nextCharge: 'Следующее списание',
      status: 'Статус',
      actions: 'Действия',
      noData: 'Подписки не найдены.',
    },
    statuses: {
      ACTIVE: 'Активна',
      PAUSED: 'Приостановлена',
      CANCELLED: 'Отменена',
    },
    periodicity: {
      WEEK: 'Еженедельно',
      MONTH: 'Ежемесячно',
      QUARTER: 'Ежеквартально',
      YEAR: 'Ежегодно',
      CUSTOM: 'Другое',
    },
    actions: {
      edit: 'Редактировать',
      pause: 'Приостановить',
      resume: 'Возобновить',
      delete: 'Удалить',
      confirmDelete: 'Вы уверены, что хотите удалить',
      cancel: 'Отмена',
      save: 'Сохранить',
    },
    form: {
      addTitle: 'Добавить новую подписку',
      editTitle: 'Редактировать подписку',
      nameLabel: 'Название',
      namePlaceholder: 'Например, Netflix',
      costLabel: 'Стоимость',
      currencyLabel: 'Валюта',
      periodicityLabel: 'Периодичность',
      validation: {
        nameMin: 'Название должно содержать минимум 2 буквы',
        costPositive: 'Стоимость должна быть больше 0',
        currencyReq: 'Укажите валюту',
        periodicityReq: 'Укажите периодичность',
      }
    }
  },
  reports: {
    title: 'Отчёты и экспорт',
    exportCsv: 'Экспорт CSV',
    exportXlsx: 'Экспорт XLSX',
    periodLabel: 'Период отчета',
    periodPlaceholder: 'Выберите даты',
    applyFilter: 'Применить фильтр',
    expensesByCategory: 'Расходы по категориям',
    monthlyDynamics: 'Динамика расходов по месяцам',
  }
};