declare global {
  interface Window {
    OneSignalDeferred?: Array<(OneSignal: OneSignalAPI) => void>;
    OneSignal?: OneSignalAPI;
  }
}

type OneSignalAPI = {
  init: (opts: Record<string, unknown>) => Promise<void>;
  Notifications: {
    requestPermission: () => Promise<string>;
    permissionNative?: string;
  };
  User: {
    PushSubscription: {
      id?: string | null;
      optedIn?: boolean;
    };
  };
  login?: (externalId: string) => Promise<void>;
};

const APP_ID = process.env.NEXT_PUBLIC_ONESIGNAL_APP_ID || "";

export function isOneSignalConfigured() {
  return Boolean(APP_ID);
}

export function loadOneSignal(): Promise<OneSignalAPI | null> {
  if (typeof window === "undefined") return Promise.resolve(null);
  if (!APP_ID) return Promise.resolve(null);

  return new Promise((resolve) => {
    window.OneSignalDeferred = window.OneSignalDeferred || [];
    window.OneSignalDeferred.push(async (OneSignal) => {
      try {
        await OneSignal.init({
          appId: APP_ID,
          allowLocalhostAsSecureOrigin: true,
          serviceWorkerPath: "OneSignalSDKWorker.js",
          notifyButton: { enable: false },
        });
        resolve(OneSignal);
      } catch {
        resolve(OneSignal);
      }
    });

    if (!document.getElementById("onesignal-sdk")) {
      const s = document.createElement("script");
      s.id = "onesignal-sdk";
      s.src = "https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js";
      s.defer = true;
      document.head.appendChild(s);
    }

    // if already loaded
    if (window.OneSignal) {
      resolve(window.OneSignal);
    }
  });
}

export async function requestWebPush(): Promise<string | null> {
  const OneSignal = await loadOneSignal();
  if (!OneSignal) return null;

  try {
    await OneSignal.Notifications.requestPermission();
  } catch {
    // user denied — fine
  }

  // give the SDK a beat to mint the subscription id
  await new Promise((r) => setTimeout(r, 800));
  const id = OneSignal.User?.PushSubscription?.id || null;
  return id;
}
