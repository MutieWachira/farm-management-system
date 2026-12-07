import { apiRequest } from "./api";
import type {
  LoginRequest,
  LoginResponse,
  PasswordChangeRequest,
  RegisterRequest,
  TotpSetupResponse,
  User,
  UserProfileUpdateRequest,
} from "@/src/types/auth";

export function register(
  data: RegisterRequest,
): Promise<User> {
  return apiRequest<User>(
    "/api/v1/auth/register",
    {
      method: "POST",
      body: JSON.stringify(data),
    },
  );
}

export function login(
  data: LoginRequest,
): Promise<LoginResponse> {
  return apiRequest<LoginResponse>(
    "/api/v1/auth/login",
    {
      method: "POST",
      body: JSON.stringify(data),
    },
  );
}

export function beginTotpSetup(
  accessToken: string,
  current_password: string,
): Promise<TotpSetupResponse> {
  return apiRequest<TotpSetupResponse>("/api/v1/auth/me/totp/setup", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ current_password }),
  });
}

export function enableTotp(
  accessToken: string,
  code: string,
): Promise<void> {
  return apiRequest<void>("/api/v1/auth/me/totp/enable", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ code }),
  });
}

export function disableTotp(
  accessToken: string,
  data: { current_password: string; code: string },
): Promise<void> {
  return apiRequest<void>("/api/v1/auth/me/totp/disable", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify(data),
  });
}

export function getCurrentUser(
  accessToken: string,
): Promise<User> {
  return apiRequest<User>(
    "/api/v1/auth/me",
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    },
  );
}

export function updateCurrentUser(
  accessToken: string,
  data: UserProfileUpdateRequest,
): Promise<User> {
  return apiRequest<User>("/api/v1/auth/me", {
    method: "PATCH",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify(data),
  });
}

export function changePassword(
  accessToken: string,
  data: PasswordChangeRequest,
): Promise<void> {
  return apiRequest<void>("/api/v1/auth/me/password", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify(data),
  });
}