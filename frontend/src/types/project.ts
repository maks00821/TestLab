export interface Project {
  id: number;
  name: string;
  key: string;
  description: string | null;
  owner_id: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreate {
  name: string;
  key: string;
  description?: string | null;
}

export interface ProjectUpdate {
  name?: string;
  description?: string | null;
  is_active?: boolean;
}

export interface ProjectsQuery {
  page?: number;
  page_size?: number;
  search?: string;
}

export interface ProjectListResponse {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}