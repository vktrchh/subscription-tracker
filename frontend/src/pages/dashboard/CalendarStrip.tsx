import { Avatar, Box, Group, Stack, Text, Title, UnstyledButton } from '@mantine/core';
import dayjs from 'dayjs';
import { useState } from 'react';
import { formatMoney } from '../../components/money';
import { palette } from '../../theme';
import type { CalendarDay } from '../../mocks/overview';

// моментик: подписки со статусом «приостановлена» или «отменена» (F_Sub_13, F_Sub_14) здесь не показываем:
// считаем, что бэк сам не отдаёт их в календаре списаний. Надо уточнить у Вики/Viglitch.
// Цвета карточек по категориям. моментик: категории у пользователя свои (F_Sub_17), так что
// сопоставление "категория → цвет" надо будет делать иначе: например, по номеру категории по кругу.
// Пока для заглушек просто крутим три цвета.
const cardColors = [palette.lime, palette.yellow, palette.grey];

// Полоска из 30 ближайших дней (F_Calc_11) и карточки списаний выбранного дня.
export function CalendarStrip({ days }: { days: CalendarDay[] }) {
  const [selected, setSelected] = useState(days[0]?.date);
  const current = days.find((x) => x.date === selected) ?? days[0];

  return (
    <Stack gap="md">
      <Title order={3}>Ближайшие списания</Title>

      {/* Полоска листается внутри себя, поэтому вся страница горизонтально не прокручивается (NF_Usab_2). */}
      <Box style={{ overflowX: 'auto', margin: '0 -4px', padding: '4px' }}>
        <Group gap="xs" wrap="nowrap">
          {days.map((day, i) => {
            const active = day.date === current?.date;
            const dt = dayjs(day.date);
            return (
              <UnstyledButton
                key={day.date}
                onClick={() => setSelected(day.date)}
                aria-pressed={active}
                aria-label={`${dt.format('D MMMM')}, списаний: ${day.items.length}`}
                style={{
                  flex: '0 0 auto',
                  minWidth: 68,
                  padding: '8px 10px',
                  borderRadius: 999,
                  textAlign: 'center',
                  background: active ? palette.yellow : palette.cardSoft,
                  color: active ? palette.onColor : 'white',
                }}
              >
                <Text size="xs" inherit style={{ opacity: 0.8 }}>
                  {i === 0 ? 'Сегодня' : dt.format('dd')}
                </Text>
                <Text fw={800} inherit>
                  {dt.format('D')}
                </Text>
                {/* Есть ли списания в этот день, видно по цифре, а не только по цвету. */}
                <Text size="xs" inherit style={{ opacity: day.items.length ? 1 : 0.35 }}>
                  {day.items.length ? `• ${day.items.length}` : '—'}
                </Text>
              </UnstyledButton>
            );
          })}
        </Group>
      </Box>

      {current && current.items.length === 0 && (
        <Text c="dimmed">В этот день списаний нет.</Text>
      )}

      {current?.items.map((item, i) => (
        <Group
          key={item.id}
          justify="space-between"
          align="flex-start"
          wrap="nowrap"
          p="md"
          style={{ background: cardColors[i % cardColors.length], color: palette.onColor, borderRadius: 24 }}
        >
          <div style={{ minWidth: 0 }}>
            <Text fw={800} size="lg" lh={1.2} inherit>
              {item.name}
            </Text>
            <Text size="sm" inherit style={{ opacity: 0.75 }}>
              {item.category}
              {item.isShared ? ' · ваша доля' : ''}
            </Text>
            {/* Пробный период (F_Calc_5): списывается цена триала, а после него — обычная. Пишем словами. */}
            {item.trialEndsOn && item.priceAfterTrial && (
              // Обычный Badge у Mantine обрезает длинный текст многоточием, а нам нужно, чтобы он переносился,
              // поэтому тут простая плашка.
              <Text
                size="xs"
                fw={700}
                mt={6}
                px={10}
                py={4}
                style={{ background: palette.onColor, color: 'white', borderRadius: 14, display: 'inline-block' }}
              >
                Пробный период до {dayjs(item.trialEndsOn).format('D MMMM')}, потом {formatMoney(item.priceAfterTrial, item.currency)}
              </Text>
            )}
            {item.members.length > 0 && (
              <Avatar.Group mt={8}>
                {item.members.slice(0, 3).map((m) => (
                  <Avatar key={m} size="sm" color="dark" variant="filled">
                    {m}
                  </Avatar>
                ))}
                {item.members.length > 3 && (
                  <Avatar size="sm" color="dark" variant="filled">
                    +{item.members.length - 3}
                  </Avatar>
                )}
              </Avatar.Group>
            )}
          </div>
          <Text fw={800} inherit style={{ whiteSpace: 'nowrap' }}>
            {formatMoney(item.amount, item.currency)}
          </Text>
        </Group>
      ))}
    </Stack>
  );
}
