package com.shipclub.taskapi.task.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import tools.jackson.databind.annotation.JsonDeserialize;

public record CreateTaskRequest(
        @JsonDeserialize(using = StrictStringDeserializer.class)
        @NotBlank(message = "title must not be blank")
        @Size(max = 120, message = "title must contain at most 120 characters")
        String title) {
}
