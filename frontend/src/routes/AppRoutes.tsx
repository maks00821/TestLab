import { Route, Routes, Navigate } from 'react-router-dom';
import { Layout } from '../components/Layout';
import { RequireAuth } from '../auth/RequireAuth';
import { RequireRole } from '../auth/RequireRole';
import { LoginPage } from '../pages/LoginPage';
import { DashboardPage } from '../pages/DashboardPage';
import { ProjectsPage } from '../pages/ProjectsPage';
import { ProjectFormPage } from '../pages/ProjectFormPage';
import { ProjectDetailsPage } from '../pages/ProjectDetailsPage';
import { TestCasesPage } from '../pages/TestCasesPage';
import { TestCaseFormPage } from '../pages/TestCaseFormPage';
import { TestCaseDetailsPage } from '../pages/TestCaseDetailsPage';
import { TestRunsPage } from '../pages/TestRunsPage';
import { TestRunFormPage } from '../pages/TestRunFormPage';
import { TestRunDetailsPage } from '../pages/TestRunDetailsPage';
import { BugsPage } from '../pages/BugsPage';
import { BugFormPage } from '../pages/BugFormPage';
import { BugDetailsPage } from '../pages/BugDetailsPage';
import { UsersPage } from '../pages/UsersPage';
import { UserFormPage } from '../pages/UserFormPage';
import { UserDetailsPage } from '../pages/UserDetailsPage';

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />

        <Route path="/projects" element={<ProjectsPage />} />
        <Route path="/projects/new" element={<ProjectFormPage />} />
        <Route path="/projects/:id" element={<ProjectDetailsPage />} />
        <Route path="/projects/:id/edit" element={<ProjectFormPage />} />

        <Route path="/test-cases" element={<TestCasesPage />} />
        <Route path="/test-cases/new" element={<TestCaseFormPage />} />
        <Route path="/test-cases/:id" element={<TestCaseDetailsPage />} />
        <Route path="/test-cases/:id/edit" element={<TestCaseFormPage />} />

        <Route path="/test-runs" element={<TestRunsPage />} />
        <Route path="/test-runs/new" element={<TestRunFormPage />} />
        <Route path="/test-runs/:id" element={<TestRunDetailsPage />} />

        <Route path="/bugs" element={<BugsPage />} />
        <Route path="/bugs/new" element={<BugFormPage />} />
        <Route path="/bugs/:id" element={<BugDetailsPage />} />
        <Route path="/bugs/:id/edit" element={<BugFormPage />} />

        <Route
          path="/users"
          element={
            <RequireRole roles={['ADMIN']}>
              <UsersPage />
            </RequireRole>
          }
        />
        <Route
          path="/users/new"
          element={
            <RequireRole roles={['ADMIN']}>
              <UserFormPage />
            </RequireRole>
          }
        />
        <Route
          path="/users/:id"
          element={
            <RequireRole roles={['ADMIN']}>
              <UserDetailsPage />
            </RequireRole>
          }
        />
        <Route
          path="/users/:id/edit"
          element={
            <RequireRole roles={['ADMIN']}>
              <UserFormPage />
            </RequireRole>
          }
        />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Route>

      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}