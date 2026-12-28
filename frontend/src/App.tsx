import React, { useState } from 'react';
import { Layout } from './components/Layout';
import { LandingPage } from './pages/LandingPage';
import { ExecutiveOverview } from './pages/ExecutiveOverview';
import { PartnerIntelligence } from './pages/PartnerIntelligence';
import { TechnicianIntelligence } from './pages/TechnicianIntelligence';
import { CapacityPlanning } from './pages/CapacityPlanning';
import { CommercialIntelligence } from './pages/CommercialIntelligence';
import { FieldIntelligence } from './pages/FieldIntelligence';
import { AgentConsole } from './pages/AgentConsole';
import { KnowledgeBase } from './pages/KnowledgeBase';
import type { NavPage } from './types';

export function App() {
  const [page, setPage] = useState<NavPage>('landing');
  const [region, setRegion] = useState<string>('All Regions');
  const [selectedPartnerId, setSelectedPartnerId] = useState<string | undefined>(undefined);

  const navigate = (target: NavPage, partnerId?: string) => {
    if (partnerId) setSelectedPartnerId(partnerId);
    setPage(target);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  if (page === 'landing') {
    return <LandingPage onNavigate={navigate} />;
  }

  return (
    <Layout page={page} onNavigate={navigate} region={region} onRegionChange={setRegion}>
      {page === 'overview' && <ExecutiveOverview region={region} onNavigate={navigate} />}
      {page === 'partners' && <PartnerIntelligence region={region} initialPartnerId={selectedPartnerId} />}
      {page === 'technicians' && <TechnicianIntelligence region={region} />}
      {page === 'capacity' && <CapacityPlanning region={region} />}
      {page === 'commercial' && <CommercialIntelligence region={region} />}
      {page === 'field' && <FieldIntelligence region={region} />}
      {page === 'agent' && <AgentConsole />}
      {page === 'knowledge' && <KnowledgeBase />}
    </Layout>
  );
}

export default App;
