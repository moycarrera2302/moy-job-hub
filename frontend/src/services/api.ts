// MoyJobHub — API Client
import type { Contact, Company, Job, Interaction, DashboardStats, WarmMatch, FollowUpReminder, OutreachDraft } from '../types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...((options.headers as Record<string, string>) || {}) },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Network error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  return response.json();
}

export const api = {
  // Dashboard
  getStats: () => request<DashboardStats>('/dashboard/stats'),
  getFollowUps: () => request<FollowUpReminder[]>('/dashboard/follow-ups'),
  getWarmMatches: () => request<WarmMatch[]>('/dashboard/warm-matches'),

  // Contacts
  listContacts: (params?: Record<string, string>) => {
    const query = params ? '?' + new URLSearchParams(params).toString() : '';
    return request<Contact[]>(`/contacts${query}`);
  },
  getContact: (id: string) => request<Contact>(`/contacts/${id}`),
  createContact: (data: Partial<Contact>) => request<Contact>('/contacts', { method: 'POST', body: JSON.stringify(data) }),
  updateContact: (id: string, data: Partial<Contact>) => request<Contact>(`/contacts/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  deleteContact: (id: string) => request<void>(`/contacts/${id}`, { method: 'DELETE' }),

  // Interactions
  listInteractions: (contactId: string) => request<Interaction[]>(`/contacts/${contactId}/interactions`),
  logInteraction: (contactId: string, data: Partial<Interaction>) =>
    request<Interaction>(`/contacts/${contactId}/interactions`, { method: 'POST', body: JSON.stringify(data) }),

  // Companies
  listCompanies: (params?: Record<string, string>) => {
    const query = params ? '?' + new URLSearchParams(params).toString() : '';
    return request<Company[]>(`/companies${query}`);
  },
  createCompany: (data: Partial<Company>) => request<Company>('/companies', { method: 'POST', body: JSON.stringify(data) }),

  // Jobs
  listJobs: (params?: Record<string, string>) => {
    const query = params ? '?' + new URLSearchParams(params).toString() : '';
    return request<Job[]>(`/jobs${query}`);
  },
  createJob: (data: Partial<Job>) => request<Job>('/jobs', { method: 'POST', body: JSON.stringify(data) }),
  updateJob: (id: string, data: Partial<Job>) => request<Job>(`/jobs/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),

  // Scraping
  triggerGreenhouseScrape: () => request('/jobs/scrape/greenhouse', { method: 'POST' }),
  triggerMatching: () => request('/jobs/match', { method: 'POST' }),

  // Outreach
  draftOutreach: (data: { contact_id: string; job_id?: string; purpose: string; channel: string }) =>
    request<OutreachDraft>('/outreach/draft', { method: 'POST', body: JSON.stringify(data) }),
};

export default api;
