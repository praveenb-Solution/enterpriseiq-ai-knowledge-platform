export type Membership = {
  organization_id: string;
  organization_name: string;
  role: "admin" | "member";
};

export type User = {
  id: string;
  email: string;
  full_name: string;
  is_super_admin: boolean;
  memberships: Membership[];
};

export type Registration = {
  full_name: string;
  email: string;
  password: string;
  organization_name: string;
};
