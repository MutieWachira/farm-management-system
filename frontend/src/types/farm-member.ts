export type FarmRole =
  | "owner"
  | "admin"
  | "manager"
  | "worker"
  | "viewer";

export interface FarmMember {
  id: string;
  farm_id: string;
  user_id: string;
  role: FarmRole;
  joined_at: string;
  email: string;
}

export interface AddFarmMemberRequest {
  email: string;
  role: FarmRole;
}

export interface UpdateFarmMemberRequest {
  role: FarmRole;
}

export interface FarmInvitation {
  id: string;
  farm_id: string;
  email: string;
  role: Exclude<FarmRole, "owner">;
  created_at: string;
  expires_at: string;
}

export interface CreatedFarmInvitation extends FarmInvitation {
  invitation_token: string;
}

export interface AcceptFarmInvitationResponse {
  farm_id: string;
  role: Exclude<FarmRole, "owner">;
}