<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import { applicationsApi, projectsApi, uploadsApi } from "@/api";
import { apiErrorMessage } from "@/api/client";
import Modal from "@/components/Modal.vue";
import { useAuthStore } from "@/stores/auth";
import type { Application, ProjectDetail } from "@/types";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const project = ref<ProjectDetail | null>(null);
const applications = ref<Application[]>([]);
const loading = ref(true);
const error = ref("");

const showApply = ref(false);
const showInsufficient = ref(false);
const applyRole = ref("");
const coverLetter = ref("");
const cvFile = ref<File | null>(null);
const submitting = ref(false);

const STATUS_LABELS: Record<string, string> = {
  draft: "Черновик",
  recruiting: "Идёт набор",
  active: "В работе",
  finished: "Завершён",
  expired: "Истёк",
};
const DEV_FORMAT: Record<string, string> = {
  with_ai: "Разработка с ИИ",
  without_ai: "Разработка без ИИ",
};

const projectId = computed(() => Number(route.params.id));
const isCreator = computed(
  () => !!project.value && project.value.creator_id === auth.user?.id
);
const isParticipant = computed(
  () =>
    !!project.value &&
    project.value.participants.some((p) => p.user.id === auth.user?.id)
);
const availableSlots = computed(
  () => project.value?.role_slots.filter((s) => s.available_count > 0) ?? []
);
const canApply = computed(
  () =>
    !!project.value &&
    project.value.status === "recruiting" &&
    !isCreator.value &&
    !isParticipant.value
);

async function load() {
  loading.value = true;
  try {
    project.value = await projectsApi.get(projectId.value);
    if (isCreator.value || auth.isAdmin) {
      applications.value = await projectsApi.applications(projectId.value);
    }
  } catch (e) {
    error.value = apiErrorMessage(e, "Проект не найден");
  } finally {
    loading.value = false;
  }
}

function openApply() {
  if ((auth.user?.balance_stars ?? 0) < 1) {
    showInsufficient.value = true;
    return;
  }
  applyRole.value = availableSlots.value[0]?.role_name ?? "";
  showApply.value = true;
}

async function submitApply() {
  submitting.value = true;
  error.value = "";
  try {
    let cvUrl: string | undefined;
    if (cvFile.value) {
      cvUrl = (await uploadsApi.file(cvFile.value)).url;
    }
    await projectsApi.apply(projectId.value, {
      role_name: applyRole.value || undefined,
      cover_letter: coverLetter.value,
      cv_url: cvUrl,
    });
    showApply.value = false;
    await auth.fetchUser();
    await load();
    router.push({ name: "chat" });
  } catch (e: unknown) {
    const err = e as { response?: { status?: number } };
    if (err.response?.status === 402) {
      showApply.value = false;
      showInsufficient.value = true;
    } else {
      error.value = apiErrorMessage(e, "Не удалось отправить заявку");
    }
  } finally {
    submitting.value = false;
  }
}

async function decide(app: Application, accept: boolean) {
  if (accept) await applicationsApi.accept(app.id);
  else await applicationsApi.reject(app.id);
  await load();
}

async function setStatus(status: string) {
  await projectsApi.changeStatus(projectId.value, status);
  await load();
}

function onCv(e: Event) {
  cvFile.value = (e.target as HTMLInputElement).files?.[0] ?? null;
}

onMounted(load);
</script>

<template>
  <div v-if="loading" class="py-20 text-center text-muted">Загрузка...</div>
  <div v-else-if="!project" class="card p-12 text-center">{{ error }}</div>
  <div v-else class="grid gap-6 lg:grid-cols-3">
    <!-- Main -->
    <div class="space-y-6 lg:col-span-2">
      <div class="card p-7">
        <div class="mb-3 flex flex-wrap items-center gap-2">
          <span class="chip">{{ project.project_type === "custom" ? "Кастомный" : "Базовый" }}</span>
          <span class="chip">{{ STATUS_LABELS[project.status] }}</span>
          <span v-if="project.dev_format" class="chip">{{ DEV_FORMAT[project.dev_format] }}</span>
        </div>
        <h1 class="mb-3 text-3xl font-extrabold">{{ project.title }}</h1>
        <p class="whitespace-pre-line text-muted">{{ project.description }}</p>

        <div v-if="project.idea" class="mt-5">
          <h3 class="font-bold">Идея проекта</h3>
          <p class="whitespace-pre-line text-muted">{{ project.idea }}</p>
        </div>
        <div v-if="project.tech_spec" class="mt-3">
          <h3 class="font-bold">Техническое задание</h3>
          <p class="whitespace-pre-line text-muted">{{ project.tech_spec }}</p>
        </div>
      </div>

      <!-- Roles -->
      <div class="card p-7">
        <h2 class="mb-4 text-xl font-extrabold">Роли и слоты</h2>
        <div v-if="!project.role_slots.length" class="text-muted">Роли не указаны</div>
        <div v-else class="space-y-3">
          <div
            v-for="slot in project.role_slots"
            :key="slot.id"
            class="flex items-center justify-between rounded-2xl bg-peach-50 px-4 py-3 dark:bg-white/5"
          >
            <span class="font-bold">{{ slot.role_name }}</span>
            <span class="text-sm text-muted">
              занято {{ slot.filled_count }}/{{ slot.needed_count }}
              <span v-if="slot.available_count > 0" class="ml-1 text-emerald-600">
                · свободно {{ slot.available_count }}
              </span>
            </span>
          </div>
        </div>
      </div>

      <!-- Applications (author/admin) -->
      <div v-if="(isCreator || auth.isAdmin) && applications.length" class="card p-7">
        <h2 class="mb-4 text-xl font-extrabold">Заявки ({{ applications.length }})</h2>
        <div class="space-y-3">
          <div
            v-for="app in applications"
            :key="app.id"
            class="rounded-2xl border border-black/5 p-4 dark:border-white/5"
          >
            <div class="flex items-center justify-between">
              <div>
                <p class="font-bold">{{ app.applicant.username }}</p>
                <p class="text-sm text-muted">Роль: {{ app.role_name || "—" }}</p>
              </div>
              <span class="chip">{{ app.status }}</span>
            </div>
            <p v-if="app.cover_letter" class="mt-2 text-sm text-muted">{{ app.cover_letter }}</p>
            <div v-if="app.status === 'pending'" class="mt-3 flex gap-2">
              <button class="btn-primary !py-1.5" @click="decide(app, true)">Принять</button>
              <button class="btn-ghost !py-1.5" @click="decide(app, false)">Отклонить</button>
              <router-link
                v-if="app.conversation_id"
                :to="`/app/chat/${app.conversation_id}`"
                class="btn-soft !py-1.5"
              >
                Чат
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Sidebar -->
    <div class="space-y-6">
      <div class="card p-7">
        <div class="mb-4 space-y-2 text-sm">
          <div class="flex justify-between">
            <span class="text-muted">Участники</span>
            <span class="font-bold">
              {{ project.participants_count }}/{{ Math.max(project.needed_count, project.participants_count) }}
            </span>
          </div>
          <div class="flex justify-between">
            <span class="text-muted">Команда</span>
            <span class="font-bold">{{ project.participants_min }}–{{ project.participants_max }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-muted">Старт</span>
            <span class="font-bold">{{ new Date(project.start_date).toLocaleDateString("ru") }}</span>
          </div>
        </div>

        <button v-if="canApply" class="btn-primary w-full" @click="openApply">
          Принять участие · ⭐1
        </button>
        <p v-else-if="isParticipant" class="rounded-2xl bg-emerald-50 px-4 py-3 text-center font-semibold text-emerald-700 dark:bg-emerald-500/10">
          Вы участвуете в проекте ✅
        </p>
        <p v-else-if="project.status !== 'recruiting'" class="text-center text-sm text-muted">
          Набор в проект закрыт
        </p>
      </div>

      <!-- Creator controls -->
      <div v-if="isCreator || auth.isAdmin" class="card p-7">
        <h3 class="mb-3 font-bold">Управление проектом</h3>
        <div class="flex flex-wrap gap-2">
          <button class="btn-soft !py-1.5" @click="setStatus('active')">В работу</button>
          <button class="btn-soft !py-1.5" @click="setStatus('finished')">Завершить</button>
          <button class="btn-ghost !py-1.5" @click="setStatus('recruiting')">Набор</button>
        </div>
      </div>

      <!-- Participants -->
      <div class="card p-7">
        <h3 class="mb-3 font-bold">Команда</h3>
        <div class="space-y-2">
          <div v-for="p in project.participants" :key="p.user.id" class="flex items-center gap-3">
            <div class="flex h-9 w-9 items-center justify-center rounded-full bg-peach-100 font-bold text-peach-700">
              {{ p.user.username.charAt(0).toUpperCase() }}
            </div>
            <div>
              <p class="text-sm font-bold">{{ p.user.username }}</p>
              <p class="text-xs text-muted">{{ p.is_author ? "Автор" : p.role_name || "Участник" }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Apply modal -->
    <Modal v-if="showApply" title="Заявка на участие" @close="showApply = false">
      <div class="space-y-4">
        <div>
          <label class="label">Роль</label>
          <select v-model="applyRole" class="input">
            <option v-for="s in availableSlots" :key="s.id" :value="s.role_name">
              {{ s.role_name }} (свободно {{ s.available_count }})
            </option>
          </select>
        </div>
        <div>
          <label class="label">Сопроводительное письмо</label>
          <textarea v-model="coverLetter" rows="4" class="input" placeholder="Почему вы хотите участвовать..."></textarea>
        </div>
        <div>
          <label class="label">Резюме (необязательно)</label>
          <input type="file" accept=".pdf,.doc,.docx" class="input" @change="onCv" />
        </div>
        <p v-if="error" class="text-sm font-semibold text-rose-500">{{ error }}</p>
        <button class="btn-primary w-full" :disabled="submitting" @click="submitApply">
          {{ submitting ? "Отправляем..." : "Отправить заявку · ⭐1" }}
        </button>
      </div>
    </Modal>

    <!-- Insufficient stars modal -->
    <Modal v-if="showInsufficient" title="Недостаточно звёзд" @close="showInsufficient = false">
      <p class="text-muted">
        Для участия в проекте нужна 1 звезда, но на балансе их недостаточно.
        Пополните баланс в профиле, чтобы продолжить.
      </p>
      <div class="mt-6 flex justify-end gap-3">
        <button class="btn-ghost" @click="showInsufficient = false">Позже</button>
        <router-link to="/app/profile" class="btn-primary">Пополнить баланс</router-link>
      </div>
    </Modal>
  </div>
</template>
