import {SimpleGrid, Stack, Title} from '@mantine/core';
import {useDisclosure} from '@mantine/hooks';
import {useOverview, useSaveLimit} from '../api/overview';
import {QueryState} from '../components/QueryState';
import {ru} from '../i18n/ru';
import {CalendarStrip} from './dashboard/CalendarStrip';
import {ForecastCard} from './dashboard/ForecastCard';
import {LimitModal} from './dashboard/LimitModal';
import {SummaryCard} from './dashboard/SummaryCard';

// Экран «Обзор» (задача #20). Данные берём через useOverview(): моки это или настоящий бэк, решает
// переключатель в src/api/config.ts, экран про это не знает.
export function Dashboard() {
    const {data, isLoading, error, refetch} = useOverview();
    const saveLimit = useSaveLimit();
    const [limitOpened, limitModal] = useDisclosure(false);

    return (
        <Stack gap="lg">
            <Title order={2}>{ru.nav.dashboard}</Title>
            <QueryState isLoading={isLoading} error={error} onRetry={() => void refetch()}>
                {data && (
                    <>
                        {/* На телефоне всё в одну колонку, на широком экране — в две. */}
                        <SimpleGrid cols={{base: 1, md: 2}} spacing="lg">
                            <Stack gap="lg">
                                <SummaryCard data={data} onEditLimit={limitModal.open}/>
                                <ForecastCard months={data.forecast} currency={data.baseCurrency}/>
                            </Stack>
                            <CalendarStrip days={data.calendar}/>
                        </SimpleGrid>

                        {limitOpened && (
                            <LimitModal
                                opened={limitOpened}
                                onClose={limitModal.close}
                                currentLimit={data.limit}
                                currency={data.baseCurrency}
                                saving={saveLimit.isPending}
                                onSave={async (limit) => {
                                    await saveLimit.mutateAsync(limit);
                                }}
                            />
                        )}
                    </>
                )}
            </QueryState>
        </Stack>
    );
}
