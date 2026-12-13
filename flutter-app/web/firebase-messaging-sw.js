importScripts("https://www.gstatic.com/firebasejs/10.7.0/firebase-app-compat.js");
importScripts("https://www.gstatic.com/firebasejs/10.7.0/firebase-messaging-compat.js");

firebase.initializeApp({
  apiKey: "AIzaSyBSHGO2Wu-y8IDQua7xsLSwqTGMsmdaTfY",
  authDomain: "lexilingo-6ede8.firebaseapp.com",
  projectId: "lexilingo-6ede8",
  storageBucket: "lexilingo-6ede8.firebasestorage.app",
  messagingSenderId: "768953579475",
  appId: "1:768953579475:web:45069767b473a2da2aa126",
});

const messaging = firebase.messaging();

messaging.onBackgroundMessage((payload) => {
  const { title, body, icon } = payload.notification ?? {};
  self.registration.showNotification(title ?? "LexiLingo", {
    body: body ?? "",
    icon: icon ?? "/icons/Icon-192.png",
  });
});
