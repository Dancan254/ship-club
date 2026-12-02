package com.shipclub.taskapi.task.dto;

import jakarta.validation.constraints.NotNull;
import tools.jackson.databind.annotation.JsonDeserialize;

public record UpdateTaskRequest(
        @JsonDeserialize(using = StrictBooleanDeserializer.class)
        @NotNull(message = "done is required") Boolean done) {
}
