// pdf.js v6 uses newer ECMAScript built-ins that the bundled Chromium does not
// ship yet (notably Uint8Array.prototype.toHex). Without these shims parsing a
// PDF fails with an opaque "UnknownErrorException". Keep the shims defensive:
// they only install when the runtime is missing the method.

type Uint8ArrayExt = Uint8Array & {
  toHex?: () => string;
  toBase64?: () => string;
};

function bytesOf(value: unknown): Uint8Array {
  if (value instanceof ArrayBuffer) return new Uint8Array(value);
  if (ArrayBuffer.isView(value)) {
    return new Uint8Array(value.buffer, value.byteOffset, value.byteLength);
  }
  return new Uint8Array(value as ArrayLike<number>);
}

function toHex(this: unknown): string {
  let out = '';
  for (const byte of bytesOf(this)) out += byte.toString(16).padStart(2, '0');
  return out;
}

function toBase64(this: unknown): string {
  const bytes = bytesOf(this);
  let binary = '';
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode(...bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}

const binaryPrototypes = [
  Uint8Array.prototype,
  Uint8ClampedArray.prototype,
  ArrayBuffer.prototype,
  DataView.prototype,
] as Uint8ArrayExt[];

for (const proto of binaryPrototypes) {
  if (!proto.toHex) {
    Object.defineProperty(proto, 'toHex', { configurable: true, writable: true, value: toHex });
  }
  if (!proto.toBase64) {
    Object.defineProperty(proto, 'toBase64', { configurable: true, writable: true, value: toBase64 });
  }
}

const U8 = Uint8Array as unknown as {
  fromHex?: (hex: string) => Uint8Array;
  fromBase64?: (b64: string) => Uint8Array;
};

if (!U8.fromHex) {
  U8.fromHex = (hex: string) => {
    const clean = hex.replace(/\s+/g, '');
    const out = new Uint8Array(clean.length / 2);
    for (let i = 0; i < out.length; i += 1) {
      out[i] = Number.parseInt(clean.slice(i * 2, i * 2 + 2), 16);
    }
    return out;
  };
}

if (!U8.fromBase64) {
  U8.fromBase64 = (b64: string) => {
    const binary = atob(b64.replace(/\s+/g, ''));
    const out = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
    return out;
  };
}

type SetExt = Set<unknown> & Record<string, unknown>;
const setProto = Set.prototype as SetExt;

if (!setProto.union) {
  setProto.union = function union(this: Set<unknown>, other: Iterable<unknown>) {
    const out = new Set(this);
    for (const value of other) out.add(value);
    return out;
  };
}
if (!setProto.intersection) {
  setProto.intersection = function intersection(this: Set<unknown>, other: Iterable<unknown>) {
    const right = new Set(other);
    const out = new Set<unknown>();
    for (const value of this) if (right.has(value)) out.add(value);
    return out;
  };
}
if (!setProto.difference) {
  setProto.difference = function difference(this: Set<unknown>, other: Iterable<unknown>) {
    const right = new Set(other);
    const out = new Set<unknown>();
    for (const value of this) if (!right.has(value)) out.add(value);
    return out;
  };
}
if (!setProto.isSubsetOf) {
  setProto.isSubsetOf = function isSubsetOf(this: Set<unknown>, other: Iterable<unknown>) {
    const right = new Set(other);
    for (const value of this) if (!right.has(value)) return false;
    return true;
  };
}

type CollectionExt = {
  getOrInsert?: (key: unknown, value: unknown) => unknown;
  getOrInsertComputed?: (key: unknown, callback: (key: unknown) => unknown) => unknown;
};

for (const proto of [Map.prototype, WeakMap.prototype] as unknown as CollectionExt[]) {
  if (!proto.getOrInsert) {
    Object.defineProperty(proto, 'getOrInsert', {
      configurable: true,
      writable: true,
      value(this: Map<unknown, unknown>, key: unknown, value: unknown) {
        if (this.has(key)) return this.get(key);
        this.set(key, value);
        return value;
      },
    });
  }
  if (!proto.getOrInsertComputed) {
    Object.defineProperty(proto, 'getOrInsertComputed', {
      configurable: true,
      writable: true,
      value(this: Map<unknown, unknown>, key: unknown, callback: (key: unknown) => unknown) {
        if (this.has(key)) return this.get(key);
        const value = callback(key);
        this.set(key, value);
        return value;
      },
    });
  }
}

const MathExt = Math as unknown as { sumPrecise?: (values: Iterable<number>) => number };
if (!MathExt.sumPrecise) {
  MathExt.sumPrecise = (values: Iterable<number>) => {
    let sum = 0;
    let compensation = 0;
    for (const value of values) {
      const next = sum + value;
      compensation += Math.abs(sum) >= Math.abs(value) ? sum - next + value : value - next + sum;
      sum = next;
    }
    return compensation ? sum + compensation : sum;
  };
}

const PromiseExt = Promise as unknown as {
  withResolvers?: <T>() => {
    promise: Promise<T>;
    resolve: (value: T | PromiseLike<T>) => void;
    reject: (reason?: unknown) => void;
  };
};

if (!PromiseExt.withResolvers) {
  PromiseExt.withResolvers = <T,>() => {
    let resolve!: (value: T | PromiseLike<T>) => void;
    let reject!: (reason?: unknown) => void;
    const promise = new Promise<T>((res, rej) => {
      resolve = res;
      reject = rej;
    });
    return { promise, resolve, reject };
  };
}
