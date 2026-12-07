export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  totp_enabled: boolean;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginResponse {
  mfa_required: boolean;
  access_token?: string;
  refresh_token?: string;
  token_type: string;
}

export interface TotpSetupResponse {
  secret: string;
  provisioning_uri: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
}

export interface LoginRequest {
  email: string;
  password: string;
  totp_code?: string;
}

export interface UserProfileUpdateRequest {
  first_name: string;
  last_name: string;
}

export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
}