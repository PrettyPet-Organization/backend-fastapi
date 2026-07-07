import api from "./client";
import type {
  Application,
  Award,
  Balance,
  Conversation,
  Message,
  NewsItem,
  Notification,
  Page,
  ProfileCompletion,
  ProjectDetail,
  ProjectShort,
  Skill,
  Tokens,
  Transaction,
  UserProfile,
} from "@/types";

export const authApi = {
  register: (payload: Record<string, unknown>) =>
    api.post<Tokens>("/auth/register", payload).then((r) => r.data),
  login: (email: string, password: string) =>
    api.post<Tokens>("/auth/login", { email, password }).then((r) => r.data),
};

export const usersApi = {
  me: () => api.get<UserProfile>("/users/me").then((r) => r.data),
  completion: () =>
    api.get<ProfileCompletion>("/users/me/completion").then((r) => r.data),
  update: (payload: Record<string, unknown>) =>
    api.patch<UserProfile>("/users/me", payload).then((r) => r.data),
  step2: (payload: Record<string, unknown>) =>
    api.put<UserProfile>("/users/me/step2", payload).then((r) => r.data),
  uploadAvatar: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return api
      .post<UserProfile>("/users/me/avatar", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data);
  },
  uploadCv: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return api
      .post<UserProfile>("/users/me/cv", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data);
  },
  addSkill: (skill_id: number, level: string) =>
    api
      .post<UserProfile>("/users/me/skills", { skill_id, level })
      .then((r) => r.data),
  removeSkill: (skillId: number) =>
    api.delete<UserProfile>(`/users/me/skills/${skillId}`).then((r) => r.data),
  skills: () => api.get<Skill[]>("/skills").then((r) => r.data),
};

export const uploadsApi = {
  file: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return api
      .post<{ url: string }>("/uploads/file", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data);
  },
};

export interface ProjectFilters {
  search?: string;
  project_type?: string;
  status?: string;
  dev_format?: string;
  role_name?: string;
  min_participants?: number;
  max_participants?: number;
  page?: number;
  size?: number;
}

export const projectsApi = {
  list: (filters: ProjectFilters = {}) =>
    api
      .get<Page<ProjectShort>>("/projects", { params: filters })
      .then((r) => r.data),
  mine: () =>
    api.get<ProjectShort[]>("/projects/mine/list").then((r) => r.data),
  get: (id: number) =>
    api.get<ProjectDetail>(`/projects/${id}`).then((r) => r.data),
  create: (payload: Record<string, unknown>) =>
    api.post<ProjectDetail>("/projects", payload).then((r) => r.data),
  update: (id: number, payload: Record<string, unknown>) =>
    api.patch<ProjectDetail>(`/projects/${id}`, payload).then((r) => r.data),
  changeStatus: (id: number, status: string) =>
    api
      .post<ProjectDetail>(`/projects/${id}/status/${status}`)
      .then((r) => r.data),
  remove: (id: number) => api.delete(`/projects/${id}`),
  applications: (id: number) =>
    api
      .get<Application[]>(`/projects/${id}/applications`)
      .then((r) => r.data),
  apply: (id: number, payload: Record<string, unknown>) =>
    api.post<Application>(`/projects/${id}/apply`, payload).then((r) => r.data),
};

export const applicationsApi = {
  mine: () => api.get<Application[]>("/applications/mine").then((r) => r.data),
  accept: (id: number) =>
    api.post<Application>(`/applications/${id}/accept`).then((r) => r.data),
  reject: (id: number) =>
    api.post<Application>(`/applications/${id}/reject`).then((r) => r.data),
};

export const chatApi = {
  mine: () =>
    api.get<Conversation[]>("/conversations/mine").then((r) => r.data),
  get: (id: number) =>
    api.get<Conversation>(`/conversations/${id}`).then((r) => r.data),
  send: (id: number, body: string, attachment_url?: string) =>
    api
      .post<Message>(`/conversations/${id}/messages`, { body, attachment_url })
      .then((r) => r.data),
};

export const awardsApi = {
  list: () => api.get<Award[]>("/awards").then((r) => r.data),
};

export const newsApi = {
  list: () => api.get<NewsItem[]>("/news").then((r) => r.data),
  get: (id: number) => api.get<NewsItem>(`/news/${id}`).then((r) => r.data),
};

export const notificationsApi = {
  list: () => api.get<Notification[]>("/notifications").then((r) => r.data),
  unreadCount: () =>
    api.get<{ count: number }>("/notifications/unread-count").then((r) => r.data),
  read: (id: number) => api.post(`/notifications/${id}/read`),
  readAll: () => api.post("/notifications/read-all"),
};

export const billingApi = {
  balance: () => api.get<Balance>("/billing/balance").then((r) => r.data),
  transactions: () =>
    api.get<Transaction[]>("/billing/transactions").then((r) => r.data),
  purchase: (amount: number) =>
    api.post<Balance>("/billing/purchase", { amount }).then((r) => r.data),
};

export const adminApi = {
  users: () => api.get("/admin/users").then((r) => r.data),
  setActive: (id: string, isActive: boolean) =>
    api.post(`/admin/users/${id}/active`, null, {
      params: { is_active: isActive },
    }),
  deleteUser: (id: string) => api.delete(`/admin/users/${id}`),
  adjustStars: (id: string, amount: number) =>
    api.post(`/admin/users/${id}/stars`, null, { params: { amount } }),
  projects: () => api.get("/admin/projects").then((r) => r.data),
  deleteProject: (id: number) => api.delete(`/admin/projects/${id}`),
  news: () => api.get("/admin/news").then((r) => r.data),
  createNews: (payload: Record<string, unknown>) =>
    api.post("/admin/news", payload).then((r) => r.data),
  updateNews: (id: number, payload: Record<string, unknown>) =>
    api.patch(`/admin/news/${id}`, payload).then((r) => r.data),
  deleteNews: (id: number) => api.delete(`/admin/news/${id}`),
};
