import {Route, Routes, Navigate} from 'react-router-dom';
import {AppLayout} from './layout/AppLayout';
import {Dashboard} from './pages/Dashboard';
import {Placeholder} from './pages/Placeholder';
import {Shared} from './pages/Shared';
import {ru} from './i18n/ru';
import Settings from './pages/Settings';
import Subscriptions from './pages/Subscriptions';
import Reports from './pages/Reports';
import Login from './pages/Login';
import Register from './pages/Register';
import {useAuth} from './context/AuthContext';

import {
    Alert,
    Button,
    Center,
    Loader,
    Stack,
} from '@mantine/core';

// A wrapper to protect routes
function ProtectedRoute({children}: { children: React.ReactNode }) {
    const {isAuthenticated} = useAuth();
    if (!isAuthenticated) {
        return <Navigate to="/login" replace/>;
    }
    return <>{children}</>;
}

export function App() {
    const {
        isLoading,
        isAuthenticated,
        restoreError,
    } = useAuth();

    if (isLoading) {
        return (
            <Center mih="100vh">
                <Loader/>
            </Center>
        );
    }

    if (restoreError) {
        return (
            <Center mih="100vh" p="md">
                <Stack>
                    <Alert color="red">{restoreError}</Alert>
                    <Button onClick={() => window.location.reload()}>
                        Повторить
                    </Button>
                </Stack>
            </Center>
        );
    }

    return (
        <Routes>
            {/* Public Routes */}
            <Route
                path="/login"
                element={
                    isAuthenticated
                        ? <Navigate to="/" replace/>
                        : <Login/>
                }
            />
            <Route
                path="/register"
                element={
                    isAuthenticated
                        ? <Navigate to="/" replace/>
                        : <Register/>
                }
            />

            {/* Protected Routes wrapped in AppLayout */}
            <Route element={<ProtectedRoute><AppLayout/></ProtectedRoute>}>
                <Route index element={<Dashboard/>}/>
                <Route path="subscriptions" element={<Subscriptions/>}/>
                <Route path="shared" element={<Shared/>}/>
                <Route path="reports" element={<Reports/>}/>
                <Route path="settings" element={<Settings/>}/>
                <Route path="*" element={<Placeholder title={ru.errors.notFound}/>}/>
            </Route>
        </Routes>
    );
}