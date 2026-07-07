<script setup lang="ts">
import { computed, ref } from "vue";
import { useRouter } from "vue-router";

import { usersApi } from "@/api";
import { apiErrorMessage } from "@/api/client";
import Modal from "@/components/Modal.vue";
import PetsBackground from "@/components/PetsBackground.vue";
import ThemeToggle from "@/components/ThemeToggle.vue";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();

const step = ref(1);
const loading = ref(false);
const error = ref("");
const showWarning = ref(false);

// Step 1
const email = ref("");
const password = ref("");
const username = ref("");
const accountType = ref<"individual" | "legal">("individual");
const isHidden = ref(false);

// Step 2
const fullName = ref("");
const age = ref<number | null>(null);
const gender = ref<"male" | "female" | "other" | "">("");
const stack = ref("");
const bio = ref("");

// Step 3
const avatarFile = ref<File | null>(null);
const cvFile = ref<File | null>(null);

const completion = computed(() => auth.completion?.completion ?? 0);

async function submitStep1() {
  error.value = "";
  loading.value = true;
  try {
    await auth.register({
      email: email.value,
      password: password.value,
      username: username.value || undefined,
      account_type: accountType.value,
      is_hidden: accountType.value === "legal" ? isHidden.value : false,
    });
    step.value = 2;
  } catch (e) {
    error.value = apiErrorMessage(e, "Не удалось зарегистрироваться");
  } finally {
    loading.value = false;
  }
}

async function submitStep2() {
  error.value = "";
  loading.value = true;
  try {
    const profile = await usersApi.step2({
      full_name: fullName.value || undefined,
      age: age.value || undefined,
      gender: gender.value || undefined,
      stack: stack.value || undefined,
      bio: bio.value || undefined,
    });
    auth.setUser(profile);
    await auth.refreshCompletion();
    step.value = 3;
  } catch (e) {
    error.value = apiErrorMessage(e);
  } finally {
    loading.value = false;
  }
}

async function submitStep3() {
  error.value = "";
  loading.value = true;
  try {
    if (avatarFile.value) auth.setUser(await usersApi.uploadAvatar(avatarFile.value));
    if (cvFile.value) auth.setUser(await usersApi.uploadCv(cvFile.value));
    await auth.refreshCompletion();
    finish();
  } catch (e) {
    error.value = apiErrorMessage(e);
  } finally {
    loading.value = false;
  }
}

function finish() {
  if (completion.value < 30) {
    showWarning.value = true;
  } else {
    router.push({ name: "home" });
  }
}

function enterPlatform() {
  showWarning.value = false;
  router.push({ name: "home" });
}

function onAvatar(e: Event) {
  avatarFile.value = (e.target as HTMLInputElement).files?.[0] ?? null;
}
function onCv(e: Event) {
  cvFile.value = (e.target as HTMLInputElement).files?.[0] ?? null;
}
</script>

<template>
  <div class="relative min-h-screen">
    <PetsBackground />
    <header class="relative z-10 mx-auto flex max-w-3xl items-center justify-between px-6 py-5">
      <router-link to="/" class="flex items-center gap-2 text-2xl font-extrabold">
        <span class="text-3xl">🐾</span> PrettyPet
      </router-link>
      <ThemeToggle />
    </header>

    <div class="relative z-10 mx-auto max-w-xl px-6 pb-16">
      <div class="card p-8">
        <!-- Progress -->
        <div class="mb-6">
          <div class="mb-2 flex items-center justify-between text-sm font-semibold">
            <span>Шаг {{ step }} из 3</span>
            <span class="text-peach-600">Профиль заполнен на {{ completion }}%</span>
          </div>
          <div class="h-2 overflow-hidden rounded-full bg-warmgray-100 dark:bg-white/10">
            <div
              class="h-full rounded-full bg-peach-500 transition-all duration-500 ease-smooth"
              :style="{ width: Math.max(completion, (step / 3) * 20) + '%' }"
            />
          </div>
        </div>

        <p v-if="error" class="mb-4 rounded-2xl bg-rose-50 px-4 py-2 text-sm font-semibold text-rose-600 dark:bg-rose-500/10">
          {{ error }}
        </p>

        <!-- Step 1 -->
        <form v-if="step === 1" class="space-y-4" @submit.prevent="submitStep1">
          <h2 class="text-2xl font-extrabold">Создание аккаунта</h2>
          <p class="text-sm text-muted">Самый быстрый способ — почта и пароль. Остальное можно заполнить позже.</p>
          <div>
            <label class="label">Почта *</label>
            <input v-model="email" type="email" required class="input" placeholder="you@example.com" />
          </div>
          <div>
            <label class="label">Пароль * (мин. 8 символов)</label>
            <input v-model="password" type="password" required minlength="8" class="input" />
          </div>
          <div>
            <label class="label">Имя пользователя (необязательно)</label>
            <input v-model="username" class="input" placeholder="Сгенерируем автоматически" />
          </div>
          <div>
            <label class="label">Тип аккаунта</label>
            <div class="flex gap-2">
              <button
                type="button"
                class="flex-1"
                :class="accountType === 'individual' ? 'btn-primary' : 'btn-soft'"
                @click="accountType = 'individual'"
              >
                Физ. лицо
              </button>
              <button
                type="button"
                class="flex-1"
                :class="accountType === 'legal' ? 'btn-primary' : 'btn-soft'"
                @click="accountType = 'legal'"
              >
                Юр. лицо
              </button>
            </div>
          </div>
          <label v-if="accountType === 'legal'" class="flex items-center gap-2 text-sm font-semibold">
            <input v-model="isHidden" type="checkbox" class="h-4 w-4 rounded" />
            Скрыть профиль на платформе
          </label>
          <button class="btn-primary w-full" :disabled="loading">
            {{ loading ? "Создаём..." : "Продолжить" }}
          </button>
        </form>

        <!-- Step 2 -->
        <form v-else-if="step === 2" class="space-y-4" @submit.prevent="submitStep2">
          <h2 class="text-2xl font-extrabold">Расскажите о себе</h2>
          <div>
            <label class="label">Имя</label>
            <input v-model="fullName" class="input" />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="label">Возраст</label>
              <input v-model.number="age" type="number" min="14" max="120" class="input" />
            </div>
            <div>
              <label class="label">Пол</label>
              <select v-model="gender" class="input">
                <option value="">—</option>
                <option value="male">Мужской</option>
                <option value="female">Женский</option>
                <option value="other">Другой</option>
              </select>
            </div>
          </div>
          <div>
            <label class="label">Стек технологий</label>
            <input v-model="stack" class="input" placeholder="Python, Vue, Docker..." />
          </div>
          <div>
            <label class="label">О себе</label>
            <textarea v-model="bio" rows="3" class="input"></textarea>
          </div>
          <div class="flex gap-3">
            <button type="button" class="btn-ghost flex-1" @click="step = 3">Пропустить</button>
            <button class="btn-primary flex-1" :disabled="loading">Далее</button>
          </div>
        </form>

        <!-- Step 3 -->
        <form v-else class="space-y-4" @submit.prevent="submitStep3">
          <h2 class="text-2xl font-extrabold">Фото и резюме</h2>
          <p class="text-sm text-muted">Финальный штрих — добавьте аватар и резюме.</p>
          <div>
            <label class="label">Фото профиля</label>
            <input type="file" accept="image/*" class="input" @change="onAvatar" />
          </div>
          <div>
            <label class="label">Резюме (PDF/DOC)</label>
            <input type="file" accept=".pdf,.doc,.docx" class="input" @change="onCv" />
          </div>
          <div class="flex gap-3">
            <button type="button" class="btn-ghost flex-1" @click="finish">Пропустить</button>
            <button class="btn-primary flex-1" :disabled="loading">
              {{ loading ? "Сохраняем..." : "Завершить" }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <Modal v-if="showWarning" title="Профиль почти пустой" @close="enterPlatform">
      <p class="text-muted">
        {{ auth.completion?.message }}
      </p>
      <div class="mt-6 flex justify-end gap-3">
        <button class="btn-ghost" @click="enterPlatform">Всё равно войти</button>
        <button class="btn-primary" @click="router.push({ name: 'profile' })">
          Дозаполнить профиль
        </button>
      </div>
    </Modal>
  </div>
</template>
