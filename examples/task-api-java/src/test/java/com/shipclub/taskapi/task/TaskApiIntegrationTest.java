package com.shipclub.taskapi.task;

import static org.assertj.core.api.Assertions.assertThat;

import com.shipclub.taskapi.BaseIntegrationTest;
import com.shipclub.taskapi.task.dto.TaskResponse;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.resttestclient.autoconfigure.AutoConfigureRestTestClient;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.client.RestTestClient;

@AutoConfigureRestTestClient
class TaskApiIntegrationTest extends BaseIntegrationTest {

    @Autowired
    private RestTestClient client;

    @Autowired
    private TaskRepository taskRepository;

    @AfterEach
    void deleteTasks() {
        taskRepository.deleteAll();
    }

    @Test
    void should_persist_and_return_distinct_tasks_when_created() {
        TaskResponse first = createTask("Write the delivery plan");
        TaskResponse second = createTask("Verify the implementation");

        assertThat(first.id()).isNotNull().isNotEqualTo(second.id());
        assertThat(first.title()).isEqualTo("Write the delivery plan");
        assertThat(first.done()).isFalse();
        assertThat(second.done()).isFalse();
        assertThat(taskRepository.findById(first.id())).isPresent()
                .get().extracting(Task::getTitle).isEqualTo(first.title());
        assertThat(taskRepository.findById(second.id())).isPresent()
                .get().extracting(Task::getTitle).isEqualTo(second.title());
    }

    @Test
    void should_return_persisted_task_when_id_exists() {
        TaskResponse created = createTask("Read me");

        client.get().uri("/tasks/{id}", created.id())
                .exchange()
                .expectStatus().isOk()
                .expectBody(TaskResponse.class).isEqualTo(created);
    }

    @Test
    void should_return_problem_detail_when_getting_unknown_task() {
        assertNotFound(client.get().uri("/tasks/{id}", 999999));
    }

    @Test
    void should_persist_both_completion_states_when_task_is_patched() {
        TaskResponse created = createTask("Toggle me");

        client.patch().uri("/tasks/{id}", created.id())
                .contentType(MediaType.APPLICATION_JSON)
                .body("{\"done\":true}")
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.id").isEqualTo(created.id())
                .jsonPath("$.done").isEqualTo(true);
        assertThat(taskRepository.findById(created.id())).isPresent()
                .get().extracting(Task::isDone).isEqualTo(true);

        client.patch().uri("/tasks/{id}", created.id())
                .contentType(MediaType.APPLICATION_JSON)
                .body("{\"done\":false}")
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.id").isEqualTo(created.id())
                .jsonPath("$.done").isEqualTo(false);
        assertThat(taskRepository.findById(created.id())).isPresent()
                .get().extracting(Task::isDone).isEqualTo(false);
    }

    @Test
    void should_return_problem_detail_when_patching_unknown_task() {
        assertNotFound(client.patch().uri("/tasks/{id}", 999999)
                .contentType(MediaType.APPLICATION_JSON)
                .body("{\"done\":true}"));
    }

    @Test
    void should_reject_missing_title_without_creating_task() {
        assertInvalidPost("{}");
        assertThat(taskRepository.count()).isZero();
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "   ", "1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901"})
    void should_reject_blank_or_over_length_title_without_creating_task(String title) {
        assertInvalidPost("{\"title\":\"" + title + "\"}");
        assertThat(taskRepository.count()).isZero();
    }

    @Test
    void should_reject_wrong_type_title_without_creating_task() {
        assertInvalidPost("{\"title\":42}");
        assertThat(taskRepository.count()).isZero();
    }

    @Test
    void should_reject_malformed_json_without_creating_task() {
        assertInvalidPost("{\"title\":");
        assertThat(taskRepository.count()).isZero();
    }

    @ParameterizedTest
    @ValueSource(strings = {"\"true\"", "1", "\"not-a-boolean\""})
    void should_reject_wrong_type_done_without_modifying_task(String done) {
        TaskResponse created = createTask("Keep me open");

        assertInvalid(client.patch().uri("/tasks/{id}", created.id())
                .contentType(MediaType.APPLICATION_JSON)
                .body("{\"done\":" + done + "}"));
        assertThat(taskRepository.findById(created.id())).isPresent()
                .get().extracting(Task::isDone).isEqualTo(false);
    }

    private TaskResponse createTask(String title) {
        return client.post().uri("/tasks")
                .contentType(MediaType.APPLICATION_JSON)
                .body("{\"title\":\"" + title + "\"}")
                .exchange()
                .expectStatus().isCreated()
                .expectHeader().valueMatches(HttpHeaders.LOCATION, ".*/tasks/\\d+$")
                .expectBody(TaskResponse.class)
                .returnResult()
                .getResponseBody();
    }

    private void assertInvalidPost(String json) {
        assertInvalid(client.post().uri("/tasks")
                .contentType(MediaType.APPLICATION_JSON)
                .body(json));
    }

    private void assertInvalid(RestTestClient.RequestHeadersSpec<?> request) {
        request.exchange()
                .expectStatus().isBadRequest()
                .expectHeader().contentType(MediaType.APPLICATION_PROBLEM_JSON)
                .expectBody()
                .jsonPath("$.status").isEqualTo(400)
                .jsonPath("$.title").isEqualTo("Invalid Request")
                .jsonPath("$.detail").exists();
    }

    private void assertNotFound(RestTestClient.RequestHeadersSpec<?> request) {
        request.exchange()
                .expectStatus().isNotFound()
                .expectHeader().contentType(MediaType.APPLICATION_PROBLEM_JSON)
                .expectBody()
                .jsonPath("$.status").isEqualTo(404)
                .jsonPath("$.title").isEqualTo("Task Not Found")
                .jsonPath("$.detail").isEqualTo("Task not found: 999999");
    }
}
