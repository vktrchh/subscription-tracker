import {Button, Group, Modal, Text} from '@mantine/core';

// Одно окно подтверждения на «исключить участника» и «выйти из подписки»: после обоих доли пересчитываются,
// и случайно нажать на такое не должно быть можно.
export function ConfirmModal(props: {
    loading: boolean;
    opened: boolean;
    title: string;
    text: string;
    confirmLabel: string;
    onClose: () => void;
    onConfirm: () => void;
}) {
    return (
        <Modal opened={props.opened} onClose={() => {
            if (!props.loading) props.onClose();
        }} title={props.title} centered>
            <Text size="sm">{props.text}</Text>
            <Group justify="flex-end" mt="lg" gap="xs">
                <Button variant="default" onClick={props.onClose} disabled={props.loading}>
                    Отмена
                </Button>
                <Button
                    color="red"
                    loading={props.loading}
                    onClick={props.onConfirm}
                >
                    {props.confirmLabel}
                </Button>
            </Group>
        </Modal>
    );
}
