import { apiRequest } from "./api";
import { getAccessToken } from "./auth_storage";

import type {
  AcceptFarmInvitationResponse,
  AddFarmMemberRequest,
  CreatedFarmInvitation,
  FarmInvitation,
  FarmMember,
  UpdateFarmMemberRequest,
} from "@/src/types/farm-member";

function authHeaders(): HeadersInit {
  const token = getAccessToken();

  if (!token) {
    throw new Error(
      "Authentication is required.",
    );
  }

  return {
    Authorization: `Bearer ${token}`,
  };
}

export function getFarmMembers(
  farmId: string,
): Promise<FarmMember[]> {
  return apiRequest<FarmMember[]>(
    `/api/v1/farms/${farmId}/members`,
    {
      headers: authHeaders(),
    },
  );
}

export function addFarmMember(
  farmId: string,
  data: AddFarmMemberRequest,
): Promise<FarmMember> {
  return apiRequest<FarmMember>(
    `/api/v1/farms/${farmId}/members`,
    {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify(data),
    },
  );
}

export function updateFarmMember(
  farmId: string,
  userId: string,
  data: UpdateFarmMemberRequest,
): Promise<FarmMember> {
  return apiRequest<FarmMember>(
    `/api/v1/farms/${farmId}/members/${userId}`,
    {
      method: "PATCH",
      headers: authHeaders(),
      body: JSON.stringify(data),
    },
  );
}

export function removeFarmMember(
  farmId: string,
  userId: string,
): Promise<void> {
  return apiRequest<void>(
    `/api/v1/farms/${farmId}/members/${userId}`,
    {
      method: "DELETE",
      headers: authHeaders(),
    },
  );
}

export function getFarmInvitations(
  farmId: string,
): Promise<FarmInvitation[]> {
  return apiRequest<FarmInvitation[]>(
    `/api/v1/farms/${farmId}/invitations`,
    {
      headers: authHeaders(),
    },
  );
}

export function createFarmInvitation(
  farmId: string,
  data: { email: string; role: Exclude<FarmInvitation["role"], "owner"> },
): Promise<CreatedFarmInvitation> {
  return apiRequest<CreatedFarmInvitation>(
    `/api/v1/farms/${farmId}/invitations`,
    {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify(data),
    },
  );
}

export function revokeFarmInvitation(
  farmId: string,
  invitationId: string,
): Promise<void> {
  return apiRequest<void>(
    `/api/v1/farms/${farmId}/invitations/${invitationId}`,
    {
      method: "DELETE",
      headers: authHeaders(),
    },
  );
}

export function acceptFarmInvitation(
  farmId: string,
  token: string,
): Promise<AcceptFarmInvitationResponse> {
  return apiRequest<AcceptFarmInvitationResponse>(
    `/api/v1/farms/${farmId}/invitations/accept`,
    {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ token }),
    },
  );
}