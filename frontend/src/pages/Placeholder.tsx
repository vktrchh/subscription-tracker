import { Text, Title } from '@mantine/core';

// Просто заглушка, чтобы маршруты было куда вести. Настоящие экраны будут
// в задачах #18–#23, там их делаем уже по-нормальному.
export function Placeholder({ title }: { title: string }) {
  return (
    <>
      <Title order={2}>{title}</Title>
      <Text c="dimmed" mt="sm">
        Раздел в разработке.
      </Text>
    </>
  );
}
