import { SimpleGrid, Stack, Text, Title } from '@mantine/core';
import { useState } from 'react';
import {
  type Member,
  type SharedSubscription,
  type SplitMethod,
  mockInvite,
  mockRecalc,
  mockRemoveMember,
  mockShared,
} from '../mocks/shared';
import { ru } from '../i18n/ru';
import { ConfirmModal } from './shared/ConfirmModal';
import { InvitationCard } from './shared/InvitationCard';
import { InviteModal } from './shared/InviteModal';
import { SharedCard } from './shared/SharedCard';
import { SplitModal } from './shared/SplitModal';

type Dialog =
  | { kind: 'invite'; subId: number }
  | { kind: 'split'; subId: number }
  | { kind: 'kick'; subId: number; member: Member }
  | { kind: 'leave'; subId: number }
  | null;

// Экран «Общие подписки» (задача #21). Пока всё на моках: см. src/mocks/shared.ts.
// моментик: когда бэк сделает эндпоинты (share, members, leave, invitations, split), заменить useState на запросы
// через TanStack Query, а после каждого действия обновлять данные подписки. Состояния «загрузка» и «ошибка»
// пока не нарисованы, как и на обзоре: показывать их не из чего.
// моментик: кнопка «Сделать подписку общей» (F_Share_1, POST /subscriptions/{id}/share), скорее всего, должна быть
// в карточке подписки на экране «Подписки» (#19, Шеллер). Тут я её не делала, надо договориться.
export function Shared() {
  const [data, setData] = useState(mockShared);
  const [dialog, setDialog] = useState<Dialog>(null);

  const update = (subId: number, fn: (s: SharedSubscription) => SharedSubscription) =>
    setData((d) => ({ ...d, subscriptions: d.subscriptions.map((s) => (s.id === subId ? fn(s) : s)) }));

  const sub = dialog ? data.subscriptions.find((s) => s.id === dialog.subId) : undefined;
  const owned = data.subscriptions.filter((s) => s.role === 'owner');
  const joined = data.subscriptions.filter((s) => s.role === 'member');

  const accept = (id: number) =>
    setData((d) => {
      const inv = d.invitations.find((i) => i.id === id);
      if (!inv) return d;
      // Принятая подписка переезжает в «Я участник». Состав и долю в моках придумываю на ходу;
      // в реальности придёт с бэка (POST /invitations/{id}/accept).
      const added: SharedSubscription = mockRecalc(
        {
          id: 1000 + id,
          name: inv.subscriptionName,
          category: 'Развлечения',
          price: inv.price,
          currency: inv.currency,
          periodLabel: inv.periodLabel,
          role: 'member',
          ownerName: inv.ownerName,
          splitMethod: 'equal',
          members: [
            { userId: 77, name: inv.ownerName, email: '', isOwner: true, status: 'accepted', splitValue: null, share: null },
            { userId: d.currentUserId, name: 'Вы', email: '', isOwner: false, status: 'accepted', splitValue: null, share: null },
          ],
        },
        'equal',
      );
      return { ...d, invitations: d.invitations.filter((i) => i.id !== id), subscriptions: [...d.subscriptions, added] };
    });

  const decline = (id: number) => setData((d) => ({ ...d, invitations: d.invitations.filter((i) => i.id !== id) }));

  return (
    <Stack gap="lg">
      <Title order={2}>{ru.nav.shared}</Title>

      {data.invitations.length > 0 && (
        <Stack gap="sm">
          <Title order={3}>Приглашения</Title>
          <SimpleGrid cols={{ base: 1, md: 2 }}>
            {data.invitations.map((inv) => (
              <InvitationCard key={inv.id} inv={inv} onAccept={() => accept(inv.id)} onDecline={() => decline(inv.id)} />
            ))}
          </SimpleGrid>
        </Stack>
      )}

      <Stack gap="sm">
        <Title order={3}>Мои общие подписки</Title>
        {owned.length === 0 ? (
          <Text c="dimmed">У вас пока нет общих подписок. Сделать подписку общей можно в разделе «Подписки».</Text>
        ) : (
          <SimpleGrid cols={{ base: 1, md: 2 }}>
            {owned.map((s) => (
              <SharedCard
                key={s.id}
                sub={s}
                currentUserId={data.currentUserId}
                onInvite={() => setDialog({ kind: 'invite', subId: s.id })}
                onSplit={() => setDialog({ kind: 'split', subId: s.id })}
                onKick={(m) => setDialog({ kind: 'kick', subId: s.id, member: m })}
                onLeave={() => undefined}
              />
            ))}
          </SimpleGrid>
        )}
      </Stack>

      {joined.length > 0 && (
        <Stack gap="sm">
          <Title order={3}>Я участник</Title>
          <SimpleGrid cols={{ base: 1, md: 2 }}>
            {joined.map((s) => (
              <SharedCard
                key={s.id}
                sub={s}
                currentUserId={data.currentUserId}
                onInvite={() => undefined}
                onSplit={() => undefined}
                onKick={() => undefined}
                onLeave={() => setDialog({ kind: 'leave', subId: s.id })}
              />
            ))}
          </SimpleGrid>
        </Stack>
      )}

      {/* Окна. key со счётчиком состава нужен, чтобы окно деления каждый раз открывалось с актуальными данными. */}
      {sub && dialog?.kind === 'invite' && (
        <InviteModal
          opened
          onClose={() => setDialog(null)}
          existingEmails={sub.members.map((m) => m.email)}
          onInvite={(email) => update(sub.id, (s) => mockInvite(s, email))}
        />
      )}
      {sub && dialog?.kind === 'split' && (
        <SplitModal
          key={sub.id + sub.splitMethod + sub.members.length}
          opened
          onClose={() => setDialog(null)}
          sub={sub}
          onSave={(method: SplitMethod, values) => update(sub.id, (s) => mockRecalc(s, method, values))}
        />
      )}
      {sub && dialog?.kind === 'kick' && (
        <ConfirmModal
          opened
          onClose={() => setDialog(null)}
          title={dialog.member.status === 'pending' ? 'Отозвать приглашение?' : 'Исключить участника?'}
          text={
            dialog.member.status === 'pending'
              ? `Приглашение для ${dialog.member.name} будет отозвано.`
              : `${dialog.member.name} больше не будет в подписке «${sub.name}». Доли остальных участников пересчитаются.`
          }
          confirmLabel={dialog.member.status === 'pending' ? 'Отозвать' : 'Исключить'}
          onConfirm={() => update(sub.id, (s) => mockRemoveMember(s, dialog.member.userId))}
        />
      )}
      {sub && dialog?.kind === 'leave' && (
        <ConfirmModal
          opened
          onClose={() => setDialog(null)}
          title="Выйти из подписки?"
          text={`Вы больше не будете участвовать в «${sub.name}». У остальных участников доли пересчитаются.`}
          confirmLabel="Выйти"
          onConfirm={() => setData((d) => ({ ...d, subscriptions: d.subscriptions.filter((s) => s.id !== sub.id) }))}
        />
      )}
    </Stack>
  );
}
