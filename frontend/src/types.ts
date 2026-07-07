export type AccountType = "individual" | "legal";
export type PlatformRole =
  | "moderator"
  | "developer"
  | "user"
  | "creator"
  | "legal";
export type ProjectType = "basic" | "custom";
export type DevFormat = "with_ai" | "without_ai";
export type ProjectStatus =
  | "draft"
  | "recruiting"
  | "active"
  | "finished"
  | "expired";
export type ApplicationStatus = "pending" | "accepted" | "rejected";
export type SkillLevel = "beginner" | "intermediate" | "advanced";
export type Gender = "male" | "female" | "other";

export interface Tokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Skill {
  id: number;
  name: string;
}

export interface UserSkill {
  skill_id: number;
  name: string;
  level: SkillLevel;
}

export interface Award {
  code: string;
  title: string;
  description: string;
  icon: string;
  tier: string;
}

export interface UserPublic {
  id: string;
  username: string;
  full_name?: string | null;
  avatar_url?: string | null;
  bio?: string | null;
  account_type: AccountType;
}

export interface UserProfile {
  id: string;
  email: string;
  username: string;
  account_type: AccountType;
  is_hidden: boolean;
  full_name?: string | null;
  age?: number | null;
  gender?: Gender | null;
  bio?: string | null;
  stack?: string | null;
  avatar_url?: string | null;
  cv_url?: string | null;
  balance_stars: number;
  profile_completion: number;
  roles: PlatformRole[];
  skills: UserSkill[];
  awards: Award[];
}

export interface ProfileCompletion {
  completion: number;
  needs_attention: boolean;
  message?: string | null;
}

export interface RoleSlot {
  id: number;
  role_name: string;
  needed_count: number;
  filled_count: number;
  available_count: number;
}

export interface Participant {
  role_name?: string | null;
  is_author: boolean;
  user: UserPublic;
}

export interface ProjectShort {
  id: number;
  title: string;
  status: ProjectStatus;
  project_type: ProjectType;
  participants_count: number;
  needed_count: number;
}

export interface ProjectDetail {
  id: number;
  title: string;
  description: string;
  project_type: ProjectType;
  dev_format?: DevFormat | null;
  status: ProjectStatus;
  idea?: string | null;
  tech_spec?: string | null;
  participants_min: number;
  participants_max: number;
  participants_count: number;
  needed_count: number;
  start_date: string;
  deadline?: string | null;
  placement_expires_at: string;
  creator_id: string;
  creator: UserPublic;
  role_slots: RoleSlot[];
  participants: Participant[];
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export interface Application {
  id: number;
  project_id: number;
  role_name?: string | null;
  cover_letter: string;
  cv_url?: string | null;
  status: ApplicationStatus;
  applicant: UserPublic;
  created_at: string;
  conversation_id?: number | null;
}

export interface Message {
  id: number;
  conversation_id: number;
  sender_id?: string | null;
  body: string;
  message_type: "text" | "system";
  attachment_url?: string | null;
  is_read: boolean;
  created_at: string;
}

export interface Conversation {
  id: number;
  application_id: number;
  project_id: number;
  author_id: string;
  applicant_id: string;
  messages: Message[];
}

export interface NewsItem {
  id: number;
  title: string;
  body: string;
  cover_url?: string | null;
  is_published: boolean;
  created_at: string;
}

export interface Notification {
  id: number;
  type: string;
  title: string;
  body: string;
  link?: string | null;
  is_read: boolean;
  created_at: string;
}

export interface Transaction {
  id: number;
  amount: number;
  balance_after: number;
  reason: string;
  note?: string | null;
  created_at: string;
}

export interface Balance {
  balance_stars: number;
  star_price_rub: number;
}
