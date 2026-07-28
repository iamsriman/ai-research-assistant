import { useMemo, useState } from 'react';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import DocumentAnalysis from './pages/DocumentAnalysis';
import Documents from './pages/Documents';
import ResearchChat from './pages/ResearchChat';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');

  const page = useMemo(() => {
    if (activePage === 'documents') return <Documents />;
    if (activePage === 'chat') return <ResearchChat />;
    if (activePage === 'analysis') return <DocumentAnalysis />;
    return <Dashboard />;
  }, [activePage]);

  return (
    <Layout activePage={activePage} onPageChange={setActivePage}>
      {page}
    </Layout>
  );
}
