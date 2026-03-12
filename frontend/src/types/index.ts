// MoyJobHub — TypeScript Types

export type ContactSource = 'conference' | 'company_visit' | 'esteem' | 'linkedin' | 'referral' | 'cold_outreach' | 'class' | 'other';
export type ContactWarmth = 'hot' | 'warm' | 'cool' | 'cold' | 'new';
export type RelationshipStrength = 'strong' | 'moderate' | 'light' | 'aspirational';
export type InteractionType = 'email' | 'linkedin_message' | 'phone_call' | 'in_person' | 'video_call' | 'coffee_chat' | 'event' | 'other';
export type JobStatus = 'new' | 'interested' | 'applied' | 'phone_screen' | 'interview' | 'offer' | 'rejected' | 'passed';

export interface Company {
  id: string;
  name: string;
  domain?: string;
  industry?: string;
  size?: string;
  location?: string;
  website?: string;
  linkedin_url?: string;
  careers_url?: string;
  is_target: boolean;
  notes?: string;
  created_at: string;
}

export interface Contact {
  id: string;
  first_name: string;
  last_name: string;
  email?: string;
  phone?: string;
  linkedin_url?: string;
  title?: string;
  department?: string;
  company_id?: string;
  source: ContactSource;
  source_detail?: string;
  warmth: ContactWarmth;
  relationship_strength: RelationshipStrength;
  how_we_met?: string;
  what_we_discussed?: string;
  can_help_with?: string;
  i_can_help_with?: string;
  tags?: string[];
  notes?: string;
  last_interaction_at?: string;
  next_follow_up?: string;
  follow_up_notes?: string;
  created_at: string;
}

export interface Interaction {
  id: string;
  contact_id: string;
  interaction_type: InteractionType;
  date: string;
  subject?: string;
  notes?: string;
  outcome?: string;
  direction: string;
  created_at: string;
}

export interface Job {
  id: string;
  title: string;
  url?: string;
  location?: string;
  description?: string;
  salary_range?: string;
  posted_at?: string;
  source: string;
  status: JobStatus;
  applied_at?: string;
  relevance_score?: number;
  has_warm_contact: boolean;
  matched_contact_ids?: string[];
  company_id?: string;
  tags?: string[];
  notes?: string;
  created_at: string;
}

export interface DashboardStats {
  total_contacts: number;
  stale_contacts: number;
  contacts_to_follow_up_today: number;
  total_jobs: number;
  new_jobs_this_week: number;
  jobs_with_warm_contact: number;
  applications_in_progress: number;
}

export interface WarmMatch {
  job_id: string;
  job_title: string;
  job_url?: string;
  job_location?: string;
  company_name: string;
  contacts: {
    id: string;
    name: string;
    title?: string;
    warmth: ContactWarmth;
    last_interaction?: string;
  }[];
}

export interface FollowUpReminder {
  contact_id: string;
  name: string;
  title?: string;
  company?: string;
  warmth: ContactWarmth;
  days_since_last_interaction?: number;
  next_follow_up?: string;
  follow_up_notes?: string;
}

export interface OutreachDraft {
  subject?: string;
  body: string;
  channel: string;
  contact_name: string;
  purpose: string;
}
