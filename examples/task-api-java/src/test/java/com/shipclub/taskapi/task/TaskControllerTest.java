package com.shipclub.taskapi.task;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.BDDMockito.given;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.HttpStatus;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.assertj.MockMvcTester;

@WebMvcTest(TaskController.class)
class TaskControllerTest {

    @Autowired
    private MockMvcTester mvc;

    @MockitoBean
    private TaskService taskService;

    @Test
    void should_hide_internal_details_when_service_fails_unexpectedly() {
        given(taskService.findById(1L)).willThrow(new IllegalStateException("sensitive database details"));

        var response = assertThat(mvc.get().uri("/tasks/{id}", 1L));
        response.hasStatus(HttpStatus.INTERNAL_SERVER_ERROR);
        response.bodyJson().extractingPath("$.status").isEqualTo(500);
        response.bodyJson().extractingPath("$.title").isEqualTo("Internal Server Error");
        response.bodyJson().extractingPath("$.detail").isEqualTo("An unexpected error occurred");
        response.bodyJson().doesNotHavePath("$.exception");
    }
}
