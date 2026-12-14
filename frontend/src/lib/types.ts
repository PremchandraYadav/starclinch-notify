export type Channel = "whatsapp" | "email" | "webpush";

export interface ChannelTemplate {
  id: number;
  channel: Channel;
  title: string;
  subject: string;
  body: string;
  provider_template_name: string;
  provider_status: string;
  is_enabled: boolean;
  variable_map: Record<string, string>;
  updated_at: string;
  created_at: string;
}

export interface TriggerRow {
  id: number;
  slug: string;
  name: string;
  description: string;
  is_active: boolean;
  whatsapp: ChannelTemplate | null;
  email: ChannelTemplate | null;
  webpush: ChannelTemplate | null;
  updated_at: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  is_admin: boolean;
  profile: {
    phone: string;
    last_seen_at: string;
    onesignal_player_id: string;
  };
}

export interface NotificationLog {
  id: number;
  trigger_slug: string;
  username: string;
  channel: Channel;
  status: string;
  recipient: string;
  payload: Record<string, unknown>;
  response: Record<string, unknown>;
  error: string;
  created_at: string;
}
