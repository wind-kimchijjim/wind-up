package com.project.back.common.domain;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "wine_notes", uniqueConstraints = {
    @UniqueConstraint(columnNames = {"wine_id", "note_id"})
})
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class WineNote {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "wine_id", nullable = false)
    private Long wineId;

    @Column(name = "note_id", nullable = false)
    private Long noteId;
}
