<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";

import { billingApi, usersApi } from "@/api";
import { apiErrorMessage } from "@/api/client";
import AwardBadge from "@/components/AwardBadge.vue";
import Modal from "@/components/Modal.vue";
import { useAuthStore } from "@/stores/auth";
import type { Skill, Transaction } from "@/types";

const auth = useAuthStore();

const editing = ref(false);
const saving = ref(false);
const error = ref("");
const skills = ref<Skill[]>([]);
const transactions = ref<Transaction[]>([]);
const showPurchase = ref(false);
const purchaseAmount = ref(1);
const newSkill = reactive({ skill_id: 0, level: "beginner" });

const form = reactive({
  username: "",
  full_name: "",
  age: null as number | null,
  gender: "" as string,
  stack: "",
  bio: "",
});

function fillForm() {
  const u = auth.user;
  if (!u) return;
  form.username = u.username;
  form.full_name = u.full_name ?? "";
  form.age = u.age ?? null;
  form.gender = u.gender ?? "";
  form.stack = u.stack ?? "";
  form.bio = u.bio ?? "";
}

async function save() {
  saving.value = true;
  error.value = "";
  try {
    const profile = await usersApi.update({
      username: form.username || undefined,
      full_name: form.full_name || undefined,
      age: form.age || undefined,
      gender: form.gender || undefined,
      stack: form.stack || undefined,
      bio: form.bio || undefined,
    });
    auth.setUser(profile);
    await auth.refreshCompletion();
    editing.value = false;
  } catch (e) {
    error.value = apiErrorMessage(e);
  } finally {
    saving.value = false;
  }
}

async function onAvatar(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  auth.setUser(await usersApi.uploadAvatar(file));
  await auth.refreshCompletion();
}

async function onCv(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  auth.setUser(await usersApi.uploadCv(file));
  await auth.refreshCompletion();
}

async function addSkill() {
  if (!newSkill.skill_id) return;
  auth.setUser(await usersApi.addSkill(newSkill.skill_id, newSkill.level));
  await auth.refreshCompletion();
}

async function removeSkill(id: number) {
  auth.setUser(await usersApi.removeSkill(id));
  await auth.refreshCompletion();
}

async function buyStars() {
  const balance = await billingApi.purchase(purchaseAmount.value);
  if (auth.user) auth.user.balance_stars = balance.balance_stars;
  showPurchase.value = false;
  transactions.value = await billingApi.transactions();
}

onMounted(async () => {
  if (!auth.user) await auth.fetchUser();
  fillForm();
  skills.value = await usersApi.skills();
  transactions.value = await billingApi.transactions();
});
</script>

<template>
  <div v-if="auth.user" class="grid gap-6 lg:grid-cols-3">
    <!-- Left column -->
    <div class="space-y-6">
      <div class="card p-7 text-center">
        <div class="mx-auto mb-3 flex h-24 w-24 items-center justify-center overflow-hidden rounded-full bg-peach-100 text-4xl font-extrabold text-peach-700">
          <img v-if="auth.user.avatar_url" :src="auth.user.avatar_url" class="h-full w-full object-cover" />
          <span v-else>{{ auth.user.username.charAt(0).toUpperCase() }}</span>
        </div>
        <h2 class="text-xl font-extrabold">{{ auth.user.full_name || auth.user.username }}</h2>
        <p class="text-sm text-muted">@{{ auth.user.username }}</p>
        <div class="mt-2 flex flex-wrap justify-center gap-1">
          <span v-for="r in auth.user.roles" :key="r" class="chip">{{ r }}</span>
        </div>
        <label class="btn-soft mt-4 w-full cursor-pointer">
          Сменить фото
          <input type="file" accept="image/*" class="hidden" @change="onAvatar" />
        </label>
      </div>

      <!-- Completion -->
      <div class="card p-6">
        <div class="mb-2 flex justify-between text-sm font-semibold">
          <span>Заполнение профиля</span>
          <span class="text-peach-600">{{ auth.user.profile_completion }}%</span>
        </div>
        <div class="h-2 overflow-hidden rounded-full bg-warmgray-100 dark:bg-white/10">
          <div class="h-full rounded-full bg-peach-500 transition-all duration-500" :style="{ width: auth.user.profile_completion + '%' }" />
        </div>
        <p v-if="auth.completion?.needs_attention" class="mt-3 text-xs text-rose-500">
          {{ auth.completion?.message }}
        </p>
      </div>

      <!-- Balance -->
      <div class="card p-6">
        <p class="text-sm text-muted">Баланс</p>
        <p class="text-3xl font-extrabold">⭐ {{ auth.user.balance_stars }}</p>
        <button class="btn-primary mt-3 w-full" @click="showPurchase = true">Пополнить</button>
      </div>
    </div>

    <!-- Right column -->
    <div class="space-y-6 lg:col-span-2">
      <!-- Info / edit -->
      <div class="card p-7">
        <div class="mb-4 flex items-center justify-between">
          <h2 class="text-xl font-extrabold">О себе</h2>
          <button class="btn-ghost !py-1.5" @click="editing = !editing; fillForm()">
            {{ editing ? "Отмена" : "Редактировать" }}
          </button>
        </div>

        <div v-if="!editing" class="space-y-2 text-sm">
          <p><span class="text-muted">Почта:</span> {{ auth.user.email }}</p>
          <p><span class="text-muted">Возраст:</span> {{ auth.user.age ?? "—" }}</p>
          <p><span class="text-muted">Стек:</span> {{ auth.user.stack || "—" }}</p>
          <p><span class="text-muted">Описание:</span> {{ auth.user.bio || "—" }}</p>
          <p v-if="auth.user.cv_url">
            <a :href="auth.user.cv_url" target="_blank" class="font-bold text-peach-600">📄 Резюме</a>
          </p>
        </div>

        <form v-else class="space-y-3" @submit.prevent="save">
          <div>
            <label class="label">Имя пользователя</label>
            <input v-model="form.username" class="input" />
          </div>
          <div>
            <label class="label">Имя</label>
            <input v-model="form.full_name" class="input" />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="label">Возраст</label>
              <input v-model.number="form.age" type="number" class="input" />
            </div>
            <div>
              <label class="label">Пол</label>
              <select v-model="form.gender" class="input">
                <option value="">—</option>
                <option value="male">Мужской</option>
                <option value="female">Женский</option>
                <option value="other">Другой</option>
              </select>
            </div>
          </div>
          <div>
            <label class="label">Стек</label>
            <input v-model="form.stack" class="input" />
          </div>
          <div>
            <label class="label">О себе</label>
            <textarea v-model="form.bio" rows="3" class="input"></textarea>
          </div>
          <label class="btn-soft w-full cursor-pointer">
            Загрузить резюме
            <input type="file" accept=".pdf,.doc,.docx" class="hidden" @change="onCv" />
          </label>
          <p v-if="error" class="text-sm font-semibold text-rose-500">{{ error }}</p>
          <button class="btn-primary w-full" :disabled="saving">Сохранить</button>
        </form>
      </div>

      <!-- Skills -->
      <div class="card p-7">
        <h2 class="mb-4 text-xl font-extrabold">Навыки</h2>
        <div class="mb-4 flex flex-wrap gap-2">
          <span v-for="s in auth.user.skills" :key="s.skill_id" class="chip">
            {{ s.name }} · {{ s.level }}
            <button class="ml-1 text-rose-400" @click="removeSkill(s.skill_id)">✕</button>
          </span>
          <span v-if="!auth.user.skills.length" class="text-sm text-muted">Навыки не добавлены</span>
        </div>
        <div class="flex gap-2">
          <select v-model.number="newSkill.skill_id" class="input">
            <option :value="0">Выберите навык</option>
            <option v-for="s in skills" :key="s.id" :value="s.id">{{ s.name }}</option>
          </select>
          <select v-model="newSkill.level" class="input w-40">
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
          <button class="btn-soft" @click="addSkill">Добавить</button>
        </div>
      </div>

      <!-- Awards -->
      <div class="card p-7">
        <h2 class="mb-4 text-xl font-extrabold">Награды 🏆</h2>
        <div v-if="auth.user.awards.length" class="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <AwardBadge v-for="a in auth.user.awards" :key="a.code" :award="a" />
        </div>
        <p v-else class="text-sm text-muted">Пока нет наград — участвуйте в проектах и заполняйте профиль!</p>
      </div>

      <!-- Transactions -->
      <div class="card p-7">
        <h2 class="mb-4 text-xl font-extrabold">История звёзд</h2>
        <div v-if="transactions.length" class="space-y-2">
          <div v-for="t in transactions" :key="t.id" class="flex justify-between text-sm">
            <span class="text-muted">{{ t.note || t.reason }}</span>
            <span :class="t.amount >= 0 ? 'text-emerald-600' : 'text-rose-500'">
              {{ t.amount >= 0 ? "+" : "" }}{{ t.amount }} ⭐
            </span>
          </div>
        </div>
        <p v-else class="text-sm text-muted">Нет операций</p>
      </div>
    </div>

    <Modal v-if="showPurchase" title="Пополнение баланса" @close="showPurchase = false">
      <p class="mb-4 text-muted">1 звезда = 500 ₽. Это демонстрационная покупка.</p>
      <input v-model.number="purchaseAmount" type="number" min="1" class="input mb-4" />
      <p class="mb-4 font-bold">К оплате: {{ purchaseAmount * 500 }} ₽</p>
      <button class="btn-primary w-full" @click="buyStars">Купить {{ purchaseAmount }} ⭐</button>
    </Modal>
  </div>
</template>
