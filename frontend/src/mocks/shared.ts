// ВАЖНО: это временные данные-заглушки для экрана «Общие подписки» (#21).
// В хлд (п. 6.2) есть только список эндпоинтов (share, members, leave, invitations, split),
// а полей ответа нет, поэтому форму данных придумала сама по задаче #21.
// моментик: когда бэк выложит схему OpenAPI, этот файл выкинуть и взять типы из src/api/schema.d.ts
// (типы руками не пишем, задача #17).
//
// Доли участников считает бэк (хлд, п. 4.2: остаток от округления уходит владельцу, сумма долей всегда равна цене).
// В моках пришлось считать самой, иначе после «исключить» или «сохранить деление» на экране ничего бы не менялось.
// Считаю в копейках целыми числами, чтобы не было ошибок округления. Все функции mock* потом удалить.

export type SplitMethod = 'equal' | 'shares' | 'percent' | 'exact';

// моментик: названия статусов приглашения в хлд не указаны (F_Share_4 говорит только про принятие и отклонение).
// Взяла три самых очевидных: ждёт ответа / принято / отклонено. Сверить с ФС.
export type MemberStatus = 'pending' | 'accepted' | 'declined';

export type Member = {
  userId: number;
  name: string;
  email: string;
  isOwner: boolean;
  status: MemberStatus;
  // Что задал владелец: вес, процент или сумма (зависит от способа). Для «поровну» пусто.
  splitValue: string | null;
  // Итоговая доля в деньгах, её отдаёт бэк. У тех, кто ещё не принял приглашение, её нет.
  share: string | null;
};

export type SharedSubscription = {
  id: number;
  name: string;
  category: string;
  price: string;
  currency: string;
  periodLabel: string;
  role: 'owner' | 'member';
  ownerName: string;
  splitMethod: SplitMethod;
  members: Member[];
};

export type Invitation = {
  id: number;
  subscriptionName: string;
  ownerName: string;
  price: string;
  currency: string;
  periodLabel: string;
};

export type AvailableSubscription = Pick<
  SharedSubscription,
  'id' | 'name' | 'category' | 'price' | 'currency' | 'periodLabel'
>;

export type SharedData = {
  currentUserId: number;
  subscriptions: SharedSubscription[];
  invitations: Invitation[];
  availableSubscriptions: AvailableSubscription[];
};

export const ME = 1;

export const mockShared: SharedData = {
  currentUserId: ME,
  availableSubscriptions: [
    {
      id: 3,
      name: 'GitHub Copilot',
      category: 'Работа',
      price: '100.00',
      currency: 'USD',
      periodLabel: 'раз в год',
    },
  ],
  invitations: [
    { id: 101, subscriptionName: 'Яндекс Плюс Семья', ownerName: 'Вика', price: '399.00', currency: 'RUB', periodLabel: 'раз в месяц' },
  ],
  subscriptions: [
    {
      id: 1,
      name: 'Netflix Premium',
      category: 'Развлечения',
      price: '1700.00',
      currency: 'RUB',
      periodLabel: 'раз в месяц',
      role: 'owner',
      ownerName: 'Вы',
      splitMethod: 'equal',
      // 1700 / 3 = 566,66 с хвостом, копейки округления (0,02) идут владельцу (хлд, п. 4.2).
      members: [
        { userId: ME, name: 'Вы', email: 'me@example.com', isOwner: true, status: 'accepted', splitValue: null, share: '566.68' },
        { userId: 2, name: 'Вика', email: 'vika@example.com', isOwner: false, status: 'accepted', splitValue: null, share: '566.66' },
        { userId: 3, name: 'Шеллер', email: 'sheller@example.com', isOwner: false, status: 'accepted', splitValue: null, share: '566.66' },
        { userId: 4, name: 'kirill', email: 'kirill@example.com', isOwner: false, status: 'pending', splitValue: null, share: null },
      ],
    },
    {
      id: 2,
      name: 'Spotify Family',
      category: 'Музыка',
      price: '269.00',
      currency: 'RUB',
      periodLabel: 'раз в месяц',
      role: 'member',
      ownerName: 'Шеллер',
      splitMethod: 'equal',
      members: [
        { userId: 3, name: 'Шеллер', email: 'sheller@example.com', isOwner: true, status: 'accepted', splitValue: null, share: '134.50' },
        { userId: ME, name: 'Вы', email: 'me@example.com', isOwner: false, status: 'accepted', splitValue: null, share: '134.50' },
      ],
    },
  ],
};

// ---------- временные «расчёты бэка» ----------

const toCents = (v: string) => Math.round(Number(v) * 100);
const fromCents = (c: number) => (c / 100).toFixed(2);

// моментик: участвуют ли в делении те, кто ещё не принял приглашение, в хлд не сказано.
// Сделала так: делим только между владельцем и теми, кто принял. Остальные пока без доли.
const takesPart = (m: Member) => m.isOwner || m.status === 'accepted';

export function mockRecalc(sub: SharedSubscription, method: SplitMethod, values: Record<number, string> = {}): SharedSubscription {
  const price = toCents(sub.price);
  const people = sub.members.filter(takesPart);
  const raw = new Map<number, number>();

  if (method === 'equal') {
    people.forEach((m) => raw.set(m.userId, Math.floor(price / people.length)));
  } else if (method === 'shares') {
    const total = people.reduce((s, m) => s + Number(values[m.userId] ?? 1), 0);
    people.forEach((m) => raw.set(m.userId, Math.floor((price * Number(values[m.userId] ?? 1)) / total)));
  } else if (method === 'percent') {
    people.forEach((m) => raw.set(m.userId, Math.floor((price * Math.round(Number(values[m.userId] ?? 0) * 100)) / 10000)));
  } else {
    people.forEach((m) => raw.set(m.userId, toCents(values[m.userId] ?? '0')));
  }

  // Остаток от округления уходит владельцу (хлд, п. 4.2), чтобы сумма долей равнялась цене.
  const sum = [...raw.values()].reduce((a, b) => a + b, 0);
  const owner = people.find((m) => m.isOwner);
  if (owner) raw.set(owner.userId, (raw.get(owner.userId) ?? 0) + (price - sum));

  return {
    ...sub,
    splitMethod: method,
    members: sub.members.map((m) => ({
      ...m,
      splitValue: method === 'equal' ? null : (values[m.userId] ?? m.splitValue),
      share: takesPart(m) ? fromCents(raw.get(m.userId) ?? 0) : null,
    })),
  };
}

export function mockInvite(sub: SharedSubscription, email: string): SharedSubscription {
  const next: Member = {
    userId: Date.now(),
    name: email.split('@')[0],
    email,
    isOwner: false,
    status: 'pending',
    splitValue: null,
    share: null,
  };
  return { ...sub, members: [...sub.members, next] };
}

// После исключения или выхода доли пересчитываются (F_Share_11, F_Share_12).
// моментик: как именно бэк пересчитывает при процентах или точных суммах, когда одного участника не стало,
// не написано (проценты уже не дадут 100). Для заглушки перевожу деление в «поровну».
// Это надо уточнить у Viglitch (задача #13) и показать пользователю понятное сообщение.
export function mockRemoveMember(
  sub: SharedSubscription,
  userId: number,
): SharedSubscription {
  const left = {
    ...sub,
    members: sub.members.filter((m) => m.userId !== userId),
  };

  const people = left.members.filter(takesPart);
  const owner = people.find((m) => m.isOwner);

  const values: Record<number, string> = Object.fromEntries(
    people.map((m) => [m.userId, m.splitValue ?? '0']),
  );

  if (sub.splitMethod === 'percent' && owner) {
    const total = people.reduce(
      (sum, m) => sum + toCents(values[m.userId]),
      0,
    );

    let distributed = 0;

    for (const m of people) {
      const percent = total > 0
        ? Math.floor(toCents(values[m.userId]) * 10000 / total)
        : 0;

      values[m.userId] = fromCents(percent);
      distributed += percent;
    }

    values[owner.userId] = fromCents(
      toCents(values[owner.userId]) + 10000 - distributed,
    );
  }

  if (sub.splitMethod === 'exact' && owner) {
    const othersTotal = people
      .filter((m) => !m.isOwner)
      .reduce(
        (sum, m) => sum + toCents(values[m.userId]),
        0,
      );

    values[owner.userId] = fromCents(
      toCents(sub.price) - othersTotal,
    );
  }

  if (sub.splitMethod === 'shares') {
    for (const m of people) {
      values[m.userId] = m.splitValue ?? '1';
    }
  }

  return mockRecalc(left, sub.splitMethod, values);
}
