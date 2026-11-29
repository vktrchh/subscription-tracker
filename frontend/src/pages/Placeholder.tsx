import { Text, Title } from '@mantine/core';

// Заглушка экрана. Реальные экраны делаются в задачах #18–#23.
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
