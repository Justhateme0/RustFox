/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/. */

export class RustFoxActivityChild extends JSWindowActorChild {
  #edited = false;

  handleEvent() {
    // Keep only a flag for this document. Do not send form values across IPC.
    this.#edited = true;
  }

  receiveMessage({ name }) {
    const doc = this.document;
    if (
      name !== "RustFox:CanSleep" ||
      this.#edited ||
      !doc ||
      doc.readyState !== "complete" ||
      doc.visibilityState !== "hidden" ||
      doc.designMode === "on" ||
      doc.querySelector('[contenteditable]:not([contenteditable="false"])')
    ) {
      return false;
    }
    for (const media of doc.querySelectorAll("audio, video")) {
      if (media.srcObject || (!media.paused && !media.ended)) {
        return false;
      }
    }
    for (const field of doc.querySelectorAll("input, textarea, select")) {
      if (field.localName === "select") {
        if (Array.from(field.options).some(o => o.selected !== o.defaultSelected)) {
          return false;
        }
      } else if (field.type === "file") {
        if (field.files?.length) {
          return false;
        }
      } else if (field.type === "radio" || field.type === "checkbox") {
        if (field.checked !== field.defaultChecked) {
          return false;
        }
      } else if (field.type !== "hidden" && field.value !== field.defaultValue) {
        return false;
      }
    }
    return true;
  }
}
