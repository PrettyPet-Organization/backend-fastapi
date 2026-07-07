import { describe, expect, it } from "vitest";

import { apiErrorMessage } from "./client";

describe("apiErrorMessage", () => {
  it("returns string detail from response", () => {
    const error = { response: { data: { detail: "Недостаточно звёзд" } } };
    expect(apiErrorMessage(error)).toBe("Недостаточно звёзд");
  });

  it("returns first validation message from array detail", () => {
    const error = {
      response: { data: { detail: [{ msg: "value is not valid" }] } },
    };
    expect(apiErrorMessage(error)).toBe("value is not valid");
  });

  it("falls back to default message", () => {
    expect(apiErrorMessage({}, "По умолчанию")).toBe("По умолчанию");
  });
});
